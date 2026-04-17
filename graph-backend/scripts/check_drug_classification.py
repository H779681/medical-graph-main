"""
检查数据库中药物分类情况
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from py2neo import Graph
from app.config import Config

def check_drug_classification():
    """检查药物分类情况"""
    
    # 连接Neo4j数据库
    try:
        graph = Graph(
            uri=f'bolt://127.0.0.1:{Config.NEO4J_BOLT_PORT}',
            auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD),
            name=Config.NEO4J_DATABASE
        )
        print("✓ 成功连接到Neo4j数据库\n")
    except Exception as e:
        print(f"✗ 连接数据库失败: {e}")
        return
    
    try:
        # 1. 检查总节点数
        result = graph.run("MATCH (d:Drug) RETURN count(d) as total").data()
        total = result[0]['total'] if result else 0
        print(f"📊 数据库中Drug节点总数: {total}\n")
        
        if total == 0:
            print("⚠️ 数据库中没有药物数据！")
            return
        
        # 2. 检查groups字段的分布情况
        print("=" * 60)
        print("1️⃣  检查groups字段的值分布")
        print("=" * 60)
        
        query = """
        MATCH (d:Drug)
        WHERE d.groups IS NOT NULL
        RETURN d.groups as groups, count(d) as count
        ORDER BY count DESC
        LIMIT 20
        """
        
        results = graph.run(query).data()
        print(f"\n前20种最常见的groups值：")
        for row in results:
            groups = row['groups']
            count = row['count']
            print(f"  - {groups!r}: {count} 个药物")
        
        # 3. 检查包含特定关键词的药物数量
        print("\n" + "=" * 60)
        print("2️⃣  检查包含特定状态的drug数量")
        print("=" * 60)
        
        status_checks = [
            ('approved', '包含 "approved"'),
            ('withdrawn', '包含 "withdrawn"'),
            ('investigational', '包含 "investigational"'),
            ('experimental', '包含 "experimental"'),
        ]
        
        for status, description in status_checks:
            query = f"""
            MATCH (d:Drug)
            WHERE d.groups CONTAINS '{status}'
            RETURN count(d) as count
            """
            result = graph.run(query).data()
            count = result[0]['count'] if result else 0
            print(f"  - {description}: {count} 个药物")
        
        # 4. 查看示例数据
        print("\n" + "=" * 60)
        print("3️⃣  示例药物数据（前10条）")
        print("=" * 60)
        
        query = """
        MATCH (d:Drug)
        RETURN d.drugbank_id as id, d.name as name, d.groups as groups
        ORDER BY d.drugbank_id
        LIMIT 10
        """
        
        results = graph.run(query).data()
        for row in results:
            drug_id = row['id']
            name = row['name']
            groups = row['groups']
            print(f"  ID: {drug_id}")
            print(f"  名称: {name}")
            print(f"  Groups: {groups!r} (类型: {type(groups).__name__})")
            print(f"  ---")
        
        # 5. 检查groups字段的数据类型
        print("\n" + "=" * 60)
        print("4️⃣  检查groups字段的数据类型")
        print("=" * 60)
        
        query = """
        MATCH (d:Drug)
        WITH d, 
             CASE 
               WHEN d.groups IS NULL THEN 'NULL'
               WHEN size(d.groups) > 0 THEN 'LIST/ARRAY'
               ELSE 'EMPTY'
             END as type_category
        RETURN type_category, count(d) as count
        ORDER BY count DESC
        """
        
        results = graph.run(query).data()
        for row in results:
            category = row['type_category']
            count = row['count']
            print(f"  - {category}: {count} 个药物")
        
        # 6. 测试前端分类逻辑
        print("\n" + "=" * 60)
        print("5️⃣  模拟前端分类逻辑测试")
        print("=" * 60)
        
        query = """
        MATCH (d:Drug)
        RETURN d.drugbank_id as id, d.name as name, d.groups as groups
        LIMIT 50
        """
        
        results = graph.run(query).data()
        
        approved_count = 0
        withdrawn_count = 0
        investigational_count = 0
        unclassified_count = 0
        
        for row in results:
            groups = row['groups']
            
            # 模拟前端解析逻辑
            if isinstance(groups, str):
                # 尝试JSON解析
                try:
                    import json
                    groups_array = json.loads(groups)
                except:
                    # 按分号或逗号分割（使用replace）
                    groups_str = groups.replace(';', ',')
                    groups_array = [g.strip() for g in groups_str.split(',') if g.strip()]
            elif isinstance(groups, list):
                groups_array = groups
            else:
                groups_array = []
            
            # 分类
            if 'withdrawn' in groups_array:
                withdrawn_count += 1
            elif 'approved' in groups_array:
                approved_count += 1
            elif len(groups_array) > 0 and 'approved' not in groups_array and 'withdrawn' not in groups_array:
                investigational_count += 1
            else:
                unclassified_count += 1
        
        total_sample = len(results)
        print(f"\n样本数量: {total_sample}")
        print(f"  - 认证药物 (approved): {approved_count} ({approved_count/total_sample*100:.1f}%)")
        print(f"  - 撤回药物 (withdrawn): {withdrawn_count} ({withdrawn_count/total_sample*100:.1f}%)")
        print(f"  - 实验药物 (其他): {investigational_count} ({investigational_count/total_sample*100:.1f}%)")
        print(f"  - 未分类: {unclassified_count} ({unclassified_count/total_sample*100:.1f}%)")
        
        print("\n" + "=" * 60)
        print("✅ 检查完成")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 检查过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    check_drug_classification()
