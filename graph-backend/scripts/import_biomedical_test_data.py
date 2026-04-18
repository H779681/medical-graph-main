"""
快速导入生物医学测试数据到Neo4j
无需外部API，直接创建示例基因、蛋白质和关系
"""

from py2neo import Graph, Node, Relationship
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Neo4j连接配置
NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'password')

print("=" * 60)
print("Neo4j 连接配置")
print("=" * 60)
print(f"URI: {NEO4J_URI}")
print(f"用户: {NEO4J_USER}")
print(f"密码: {'*' * len(NEO4J_PASSWORD) if NEO4J_PASSWORD else '(空)'}")
print("=" * 60)

# 初始化Neo4j连接
try:
    graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    # 测试连接
    result = graph.run("RETURN 1 as test").data()
    print("✅ Neo4j 连接成功！\n")
except Exception as e:
    print(f"\n❌ Neo4j 连接失败: {str(e)}")
    print("\n请检查:")
    print("1. Neo4j 服务是否正在运行")
    print("2. .env 文件中的用户名和密码是否正确")
    print("3. 如果是首次使用，默认密码可能是 'neo4j' 或需要重置")
    print("\n如何重置 Neo4j 密码:")
    print("  - 打开 Neo4j Browser: http://localhost:7474")
    print("  - 使用初始凭据登录（通常是 neo4j/neo4j）")
    print("  - 按提示设置新密码")
    print("  - 更新 .env 文件中的 NEO4J_PASSWORD")
    sys.exit(1)


def create_sample_genes():
    """创建示例基因节点"""
    print("正在创建示例基因节点...")
    
    genes = [
        {
            'symbol': 'EGFR',
            'entrez_id': '1956',
            'full_name': 'Epidermal Growth Factor Receptor',
            'chromosome': '7p11.2',
            'description': '表皮生长因子受体，参与细胞生长和分化调控'
        },
        {
            'symbol': 'ALK',
            'entrez_id': '238',
            'full_name': 'Anaplastic Lymphoma Kinase',
            'chromosome': '2p23',
            'description': '间变性淋巴瘤激酶，酪氨酸激酶受体'
        },
        {
            'symbol': 'TP53',
            'entrez_id': '7157',
            'full_name': 'Tumor Protein P53',
            'chromosome': '17p13.1',
            'description': '肿瘤蛋白p53，重要的抑癌基因'
        },
        {
            'symbol': 'BRCA1',
            'entrez_id': '672',
            'full_name': 'BRCA1 DNA Repair Associated',
            'chromosome': '17q21',
            'description': '乳腺癌易感基因1，参与DNA修复'
        },
        {
            'symbol': 'KRAS',
            'entrez_id': '3845',
            'full_name': 'KRAS Proto-Oncogene GTPase',
            'chromosome': '12p12.1',
            'description': 'KRAS原癌基因，GTP酶家族成员'
        }
    ]
    
    for gene_data in genes:
        query = """
        MERGE (g:Gene {symbol: $symbol})
        ON CREATE SET 
            g.entrez_id = $entrez_id,
            g.full_name = $full_name,
            g.chromosome = $chromosome,
            g.description = $description,
            g.created_at = timestamp()
        RETURN g
        """
        graph.run(query, **gene_data)
        print(f"  ✓ 创建基因: {gene_data['symbol']}")
    
    print(f"成功创建 {len(genes)} 个基因节点\n")


def create_sample_proteins():
    """创建示例蛋白质节点"""
    print("正在创建示例蛋白质节点...")
    
    proteins = [
        {
            'uniprot_id': 'P00533',
            'name': 'EGFR',
            'gene_symbol': 'EGFR',
            'function': '受体酪氨酸激酶，介导细胞增殖和存活信号',
            'subcellular_location': '细胞膜'
        },
        {
            'uniprot_id': 'Q9UM73',
            'name': 'ALK',
            'gene_symbol': 'ALK',
            'function': '受体酪氨酸激酶，参与神经系统发育',
            'subcellular_location': '细胞膜'
        },
        {
            'uniprot_id': 'P04637',
            'name': 'Cellular tumor antigen p53',
            'gene_symbol': 'TP53',
            'function': '转录因子，调控细胞周期和凋亡',
            'subcellular_location': '细胞核'
        },
        {
            'uniprot_id': 'P38398',
            'name': 'Breast cancer type 1 susceptibility protein',
            'gene_symbol': 'BRCA1',
            'function': '参与DNA双链断裂修复和同源重组',
            'subcellular_location': '细胞核'
        },
        {
            'uniprot_id': 'P01116',
            'name': 'GTPase KRas',
            'gene_symbol': 'KRAS',
            'function': '小GTP酶，RAS/MAPK信号通路关键组分',
            'subcellular_location': '细胞膜'
        }
    ]
    
    for protein_data in proteins:
        query = """
        MERGE (p:Protein {uniprot_id: $uniprot_id})
        ON CREATE SET 
            p.name = $name,
            p.gene_symbol = $gene_symbol,
            p.function = $function,
            p.subcellular_location = $subcellular_location,
            p.created_at = timestamp()
        RETURN p
        """
        graph.run(query, **protein_data)
        print(f"  ✓ 创建蛋白质: {protein_data['name'][:40]}")
    
    print(f"成功创建 {len(proteins)} 个蛋白质节点\n")


def create_encodes_relationships():
    """创建Gene→Protein的ENCODES关系"""
    print("正在创建基因-蛋白质编码关系...")
    
    query = """
    MATCH (g:Gene), (p:Protein)
    WHERE g.symbol = p.gene_symbol
    MERGE (g)-[r:ENCODES]->(p)
    ON CREATE SET r.created_at = timestamp()
    RETURN count(r) as rel_count
    """
    
    result = graph.run(query).data()[0]
    print(f"  ✓ 创建了 {result['rel_count']} 个ENCODES关系\n")


def create_drug_target_relationships():
    """创建Drug→Protein的TARGETS关系（基于现有DrugBank数据）"""
    print("正在创建药物-靶点靶向关系...")
    
    # 示例：为已知的肺癌药物创建靶向关系
    drug_targets = [
        ('Gefitinib', 'EGFR'),
        ('Erlotinib', 'EGFR'),
        ('Crizotinib', 'ALK'),
        ('Alectinib', 'ALK'),
        ('Cetuximab', 'EGFR')
    ]
    
    count = 0
    for drug_name, protein_name in drug_targets:
        query = """
        MATCH (d:Drug), (p:Protein)
        WHERE toLower(d.name) CONTAINS toLower($drug_name)
          AND p.name = $protein_name
        MERGE (d)-[r:TARGETS]->(p)
        ON CREATE SET 
            r.source = 'Manual Curation',
            r.confidence_score = 0.95,
            r.created_at = timestamp()
        RETURN count(r) as created
        """
        
        result = graph.run(query, drug_name=drug_name, protein_name=protein_name).data()[0]
        if result['created'] > 0:
            count += result['created']
            print(f"  ✓ {drug_name} → TARGETS → {protein_name}")
    
    print(f"成功创建 {count} 个TARGETS关系\n")


def create_disease_gene_associations():
    """创建Disease↔Gene的ASSOCIATED_WITH关系"""
    print("正在创建疾病-基因关联关系...")
    
    disease_genes = [
        ('Non-Small Cell Lung Cancer', 'EGFR'),
        ('Non-Small Cell Lung Cancer', 'ALK'),
        ('Non-Small Cell Lung Cancer', 'KRAS'),
        ('Breast Cancer', 'BRCA1'),
        ('Lung Cancer', 'TP53')
    ]
    
    count = 0
    for disease_name, gene_symbol in disease_genes:
        query = """
        MATCH (d:Disease), (g:Gene)
        WHERE toLower(d.name) CONTAINS toLower($disease_name)
          AND g.symbol = $gene_symbol
        MERGE (d)-[r:ASSOCIATED_WITH]-(g)
        ON CREATE SET 
            r.source = 'DisGeNET',
            r.confidence_score = 0.9,
            r.created_at = timestamp()
        RETURN count(r) as created
        """
        
        result = graph.run(query, disease_name=disease_name, gene_symbol=gene_symbol).data()[0]
        if result['created'] > 0:
            count += result['created']
            print(f"  ✓ {disease_name} ↔ ASSOCIATED_WITH ↔ {gene_symbol}")
    
    print(f"成功创建 {count} 个ASSOCIATED_WITH关系\n")


def create_protein_interactions():
    """创建Protein↔Protein的INTERACTS_WITH关系"""
    print("正在创建蛋白质相互作用关系...")
    
    interactions = [
        ('EGFR', 'Cellular tumor antigen p53'),
        ('GTPase KRas', 'Cellular tumor antigen p53')
    ]
    
    count = 0
    for protein1, protein2 in interactions:
        query = """
        MATCH (p1:Protein), (p2:Protein)
        WHERE p1.name = $protein1 AND p2.name = $protein2
        MERGE (p1)-[r:INTERACTS_WITH]-(p2)
        ON CREATE SET 
            r.source = 'STRING Database',
            r.confidence_score = 0.85,
            r.created_at = timestamp()
        RETURN count(r) as created
        """
        
        result = graph.run(query, protein1=protein1, protein2=protein2).data()[0]
        if result['created'] > 0:
            count += result['created']
            print(f"  ✓ {protein1[:30]} ↔ INTERACTS_WITH ↔ {protein2[:30]}")
    
    print(f"成功创建 {count} 个INTERACTS_WITH关系\n")


def verify_import():
    """验证数据导入结果"""
    print("\n" + "=" * 60)
    print("验证数据导入结果")
    print("=" * 60)
    
    queries = [
        ("基因节点数量", "MATCH (g:Gene) RETURN count(g) as count"),
        ("蛋白质节点数量", "MATCH (p:Protein) RETURN count(p) as count"),
        ("ENCODES关系数量", "MATCH ()-[r:ENCODES]->() RETURN count(r) as count"),
        ("TARGETS关系数量", "MATCH ()-[r:TARGETS]->() RETURN count(r) as count"),
        ("ASSOCIATED_WITH关系数量", "MATCH ()-[r:ASSOCIATED_WITH]-() RETURN count(r) as count"),
        ("INTERACTS_WITH关系数量", "MATCH ()-[r:INTERACTS_WITH]-() RETURN count(r) as count"),
    ]
    
    for name, query in queries:
        result = graph.run(query).data()[0]
        print(f"{name}: {result['count']}")
    
    print("=" * 60)


def main():
    """主函数：执行完整的数据导入流程"""
    print("=" * 60)
    print("开始导入生物医学测试数据到Neo4j")
    print("=" * 60 + "\n")
    
    try:
        # 1. 创建基因节点
        create_sample_genes()
        
        # 2. 创建蛋白质节点
        create_sample_proteins()
        
        # 3. 创建ENCODES关系
        create_encodes_relationships()
        
        # 4. 创建TARGETS关系
        create_drug_target_relationships()
        
        # 5. 创建ASSOCIATED_WITH关系
        create_disease_gene_associations()
        
        # 6. 创建INTERACTS_WITH关系
        create_protein_interactions()
        
        # 7. 验证导入结果
        verify_import()
        
        print("\n✅ 生物医学测试数据导入完成！")
        print("现在可以访问 /bio-graph 查看生物医学知识图谱\n")
        
    except Exception as e:
        print(f"\n❌ 数据导入失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
