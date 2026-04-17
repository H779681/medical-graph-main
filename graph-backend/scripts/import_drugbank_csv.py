"""
DrugBank CSV 数据导入脚本
将 drugbank_data.csv 文件中的数据导入到 Neo4j 数据库
"""
import os
import sys
import csv
from tqdm import tqdm

# 添加父目录到路径
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from app.config import Config
from py2neo import Graph, Node


class DrugBankImporter:
    def __init__(self):
        """初始化 Neo4j 连接"""
        self.graph = Graph(
            uri=f"bolt://127.0.0.1:{Config.NEO4J_BOLT_PORT}",
            auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD),
            name=Config.NEO4J_DATABASE
        )
        
        # CSV 文件路径 - 修正路径
        # scripts 目录的父目录是 graph-backend，再上一级是 medical-graph-main
        project_root = os.path.dirname(parent_dir)
        self.csv_path = os.path.join(
            project_root,
            'graph-frontend',
            'public',
            'drug',
            'drugbank_data.csv'
        )

    def clear_existing_data(self):
        """清除现有的 Drug 节点及其关系"""
        print("正在清除现有的 Drug 节点及关系...")
        # 先删除所有与 Drug 节点相关的关系，再删除节点
        self.graph.run("MATCH (d:Drug) DETACH DELETE d")
        print("✓ 清除完成")
        
    def parse_groups(self, groups_str):
        """解析 groups 字段（分号分隔的字符串）"""
        if not groups_str or groups_str.strip() == '':
            return []
        return [g.strip() for g in groups_str.split(';') if g.strip()]
    
    def parse_targets(self, targets_str):
        """解析 targets 字段（分号分隔的字符串）"""
        if not targets_str or targets_str.strip() == '':
            return ''
        return targets_str.strip()
    
    def import_drugs(self, batch_size=100):
        """批量导入药物数据"""
        if not os.path.exists(self.csv_path):
            print(f"错误：CSV 文件不存在: {self.csv_path}")
            return False
        
        print(f"开始从 {self.csv_path} 导入数据...")
        
        # 先清除现有数据
        self.clear_existing_data()
        
        drugs_created = 0
        batch_nodes = []
        errors = []
        
        try:
            # 第一次读取：计算总行数并验证字段
            with open(self.csv_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                # 读取第一行作为示例
                first_row = next(reader, None)
                if not first_row:
                    print("错误：CSV 文件为空")
                    return False
                
                print(f"CSV 表头字段: {list(first_row.keys())}")
                print(f"示例 - drugbank_id: '{first_row.get('drugbank_id', 'N/A')}'")
                print(f"示例 - name: '{first_row.get('name', 'N/A')[:50]}'")
            
            # 计算总行数
            with open(self.csv_path, 'r', encoding='utf-8') as f:
                total_rows = sum(1 for _ in f) - 1  # 减去表头
            
            print(f"CSV 文件共有 {total_rows} 条记录\n")
            
            # 第二次读取：正式导入
            with open(self.csv_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                with tqdm(total=total_rows, desc="导入进度") as pbar:
                    for row in reader:
                        try:
                            drugbank_id = row.get('drugbank_id', '').strip()
                            name = row.get('name', '').strip()
                            
                            # 跳过空记录
                            if not drugbank_id and not name:
                                pbar.update(1)
                                continue
                            
                            # 创建 Drug 节点
                            drug_node = Node(
                                "Drug",
                                drugbank_id=drugbank_id,
                                name=name,
                                description=row.get('description', '').strip(),
                                cas_number=row.get('cas_number', '').strip(),
                                unii=row.get('unii', '').strip(),
                                groups=self.parse_groups(row.get('groups', '')),
                                approval_status=row.get('approval_status', '').strip(),
                                atc_level1=row.get('atc_level1', '').strip(),
                                therapeutic_categories=row.get('therapeutic_categories', '').strip(),
                                fda_approved=row.get('fda_approved', '').strip(),
                                targets=self.parse_targets(row.get('targets', '')),
                                uniprot_ids=row.get('uniprot_ids', '').strip(),
                                indication=row.get('indication', '').strip()
                            )
                            
                            batch_nodes.append(drug_node)
                            drugs_created += 1
                            
                            # 批量提交
                            if len(batch_nodes) >= batch_size:
                                transaction = self.graph.begin()
                                for node in batch_nodes:
                                    transaction.create(node)
                                self.graph.commit(transaction)
                                batch_nodes = []
                                
                        except Exception as e:
                            error_msg = f"第 {drugs_created + 1} 条记录出错: {e}"
                            errors.append(error_msg)
                            if len(errors) <= 5:  # 只打印前5个错误
                                print(f"\n{error_msg}")
                                print(f"数据: drugbank_id='{row.get('drugbank_id', 'N/A')}', name='{str(row.get('name', 'N/A'))[:30]}'")
                            continue
                        finally:
                            pbar.update(1)
                
                # 提交剩余的节点
                if batch_nodes:
                    transaction = self.graph.begin()
                    for node in batch_nodes:
                        transaction.create(node)
                    self.graph.commit(transaction)
                    
        except Exception as e:
            print(f"\n导入过程中发生错误: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print(f"\n✓ 导入完成！共创建 {drugs_created} 个 Drug 节点")
        if errors:
            print(f"⚠ 共有 {len(errors)} 条记录出错（已跳过）")
        return True
    
    def verify_import(self):
        """验证导入结果"""
        print("\n验证导入结果...")
        
        # 统计总数
        result = self.graph.run("MATCH (d:Drug) RETURN count(d) as total").data()
        total = result[0]['total'] if result else 0
        print(f"数据库中 Drug 节点总数: {total}")
        
        # 查看示例数据
        sample = self.graph.run("""
            MATCH (d:Drug) 
            RETURN d.drugbank_id as id, d.name as name, d.groups as groups 
            LIMIT 5
        """).data()
        
        if sample:
            print("\n示例数据:")
            for item in sample:
                print(f"  - {item['id']}: {item['name']} (groups: {item['groups']})")
        
        # 测试搜索功能
        test_search = self.graph.run("""
            MATCH (d:Drug)
            WHERE toLower(d.name) CONTAINS toLower('cold')
               OR toLower(d.indication) CONTAINS toLower('cold')
            RETURN d.name as name, d.groups as groups
            LIMIT 3
        """).data()
        
        if test_search:
            print("\n搜索 'cold' 的结果:")
            for item in test_search:
                print(f"  - {item['name']} (groups: {item['groups']})")
        else:
            print("\n未找到包含 'cold' 的药物")
        
        return total


def main():
    """主函数"""
    print("=" * 60)
    print("DrugBank CSV 数据导入工具")
    print("=" * 60)
    
    importer = DrugBankImporter()
    
    # 导入数据
    success = importer.import_drugs(batch_size=100)
    
    if success:
        # 验证导入
        total = importer.verify_import()
        
        print("\n" + "=" * 60)
        if total > 0:
            print(f"✓ 成功导入 {total} 条药物数据到 Neo4j 数据库")
            print("现在可以启动后端服务并测试药物查询功能")
        else:
            print("✗ 导入失败，数据库中无数据")
        print("=" * 60)
    else:
        print("\n✗ 导入过程出现错误")


if __name__ == "__main__":
    main()
