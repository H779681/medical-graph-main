"""
从NCBI Gene和UniProt API获取基因-蛋白质编码关系
建立 Gene → ENCODES → Protein 关系网络

数据源:
1. NCBI Gene API: 获取基因基本信息
2. UniProt API: 获取基因编码的蛋白质信息
"""

import requests
import time
from py2neo import Graph, Node, Relationship
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')

print("=" * 80)
print("从NCBI和UniProt获取基因-蛋白质编码关系")
print("=" * 80)

# 连接Neo4j
try:
    graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    result = graph.run("RETURN 1 as test").data()
    print("✅ Neo4j 连接成功\n")
except Exception as e:
    print(f"❌ Neo4j 连接失败: {e}")
    exit(1)


def get_ncbi_gene_info(gene_symbol):
    """
    从NCBI Gene API获取基因信息
    
    Args:
        gene_symbol: 基因符号 (如 "EGFR", "TP53")
    
    Returns:
        dict: 包含GeneID、官方全名等信息，失败返回None
    """
    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    
    params = {
        'db': 'gene',
        'term': f'{gene_symbol}[Gene Name] AND Homo sapiens[Organism]',
        'retmode': 'json',
        'retmax': 1
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data['esearchresult']['count'] == '0':
            return None
        
        gene_id = data['esearchresult']['idlist'][0]
        
        # 获取详细信息
        summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
        summary_params = {
            'db': 'gene',
            'id': gene_id,
            'retmode': 'json'
        }
        
        summary_response = requests.get(summary_url, params=summary_params, timeout=10)
        summary_response.raise_for_status()
        summary_data = summary_response.json()
        
        gene_info = summary_data['result'][gene_id]
        
        return {
            'gene_id': gene_id,
            'symbol': gene_info['name'],
            'full_name': gene_info['description'],
            'chromosome': gene_info.get('chromosome', 'Unknown'),
            'organism': 'Homo sapiens'
        }
    
    except Exception as e:
        print(f"  ⚠️ 获取基因 {gene_symbol} 信息失败: {e}")
        return None


def get_uniprot_proteins_by_gene(gene_symbol):
    """
    从UniProt API获取基因编码的蛋白质
    
    Args:
        gene_symbol: 基因符号
    
    Returns:
        list: 蛋白质信息列表，每个元素包含uniprot_id、protein_name等
    """
    base_url = "https://rest.uniprot.org/uniprotkb/search"
    
    # 查询参数：人类基因编码的蛋白质
    query = f"gene:{gene_symbol} AND organism_id:9606 AND reviewed:true"
    
    params = {
        'query': query,
        'format': 'json',
        'fields': 'accession,id,gene_names,protein_name,organism_name',
        'size': 10  # 最多获取10个相关蛋白质
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        proteins = []
        for item in data.get('results', []):
            # 提取UniProt ID
            uniprot_id = item.get('primaryAccession', '')
            
            # 提取蛋白质名称
            protein_name = ''
            if 'proteinDescription' in item:
                protein_name = item['proteinDescription'].get('recommendedName', {}).get('fullName', {}).get('value', '')
                if not protein_name:
                    protein_name = item['proteinDescription'].get('submissionNames', [{}])[0].get('fullName', {}).get('value', '')
            
            # 提取基因名称（用于验证）
            gene_names = []
            if 'genes' in item:
                for gene in item['genes']:
                    if 'geneName' in gene:
                        gene_names.append(gene['geneName']['value'])
            
            if uniprot_id and protein_name:
                proteins.append({
                    'uniprot_id': uniprot_id,
                    'protein_name': protein_name,
                    'gene_names': gene_names
                })
        
        return proteins
    
    except Exception as e:
        print(f"  ⚠️ 从UniProt获取 {gene_symbol} 的蛋白质失败: {e}")
        return []


def create_or_get_gene_node(gene_info):
    """创建或获取基因节点"""
    symbol = gene_info['symbol']
    
    # 查找现有节点
    existing = graph.nodes.match("Gene", name=symbol).first()
    if existing:
        # 更新信息
        existing['gene_id'] = gene_info['gene_id']
        existing['full_name'] = gene_info['full_name']
        existing['chromosome'] = gene_info['chromosome']
        graph.push(existing)
        return existing
    
    # 创建新节点
    gene_node = Node(
        "Gene",
        name=symbol,
        gene_id=gene_info['gene_id'],
        full_name=gene_info['full_name'],
        chromosome=gene_info['chromosome'],
        organism=gene_info['organism']
    )
    graph.create(gene_node)
    return gene_node


def create_or_get_protein_node(uniprot_id, protein_name):
    """创建或获取蛋白质节点"""
    # 先按UniProt ID查找
    existing = graph.nodes.match("Protein", uniprot_id=uniprot_id).first()
    if existing:
        return existing
    
    # 再按名称查找
    existing = graph.nodes.match("Protein", name=protein_name).first()
    if existing:
        # 补充UniProt ID
        if not existing.get('uniprot_id'):
            existing['uniprot_id'] = uniprot_id
            graph.push(existing)
        return existing
    
    # 创建新节点
    protein_node = Node(
        "Protein",
        name=protein_name,
        uniprot_id=uniprot_id
    )
    graph.create(protein_node)
    return protein_node


def create_encodes_relationship(gene_node, protein_node):
    """创建ENCODES关系"""
    # 检查关系是否已存在
    existing = graph.match(
        nodes=(gene_node, protein_node),
        r_type="ENCODES"
    ).first()
    
    if existing:
        return False
    
    # 创建关系
    rel = Relationship(gene_node, "ENCODES", protein_node)
    graph.create(rel)
    return True


# 主要基因列表（癌症相关的重要基因）
target_genes = [
    "EGFR", "ALK", "TP53", "BRCA1", "BRCA2", "KRAS", "BRAF", 
    "PIK3CA", "PTEN", "MYC", "RB1", "APC", "VHL", "RET",
    "MET", "ERBB2", "ABL1", "JAK2", "NOTCH1", "CDKN2A"
]

print(f"开始处理 {len(target_genes)} 个目标基因...\n")
print("-" * 80)

stats = {
    'total_genes': len(target_genes),
    'processed_genes': 0,
    'failed_genes': 0,
    'created_genes': 0,
    'found_proteins': 0,
    'created_proteins': 0,
    'created_relationships': 0,
    'skipped_relationships': 0
}

for i, gene_symbol in enumerate(target_genes, 1):
    print(f"\n[{i}/{len(target_genes)}] 处理基因: {gene_symbol}")
    
    # 1. 从NCBI获取基因信息
    print(f"  → 查询NCBI Gene...")
    gene_info = get_ncbi_gene_info(gene_symbol)
    
    if not gene_info:
        print(f"  ✗ 未找到基因 {gene_symbol} 的信息")
        stats['failed_genes'] += 1
        continue
    
    print(f"  ✓ 找到基因: {gene_info['full_name']} (GeneID: {gene_info['gene_id']})")
    
    # 2. 创建或获取基因节点
    gene_node = create_or_get_gene_node(gene_info)
    stats['processed_genes'] += 1
    
    # 3. 从UniProt获取该基因编码的蛋白质
    print(f"  → 查询UniProt...")
    proteins = get_uniprot_proteins_by_gene(gene_symbol)
    
    if not proteins:
        print(f"  ⚠ 未找到 {gene_symbol} 编码的蛋白质")
        continue
    
    print(f"  ✓ 找到 {len(proteins)} 个相关蛋白质")
    stats['found_proteins'] += len(proteins)
    
    # 4. 创建蛋白质节点和ENCODES关系
    for protein in proteins:
        protein_node = create_or_get_protein_node(
            protein['uniprot_id'],
            protein['protein_name']
        )
        
        # 创建ENCODES关系
        if create_encodes_relationship(gene_node, protein_node):
            stats['created_relationships'] += 1
            print(f"    • {gene_symbol} → ENCODES → {protein['protein_name']}")
        else:
            stats['skipped_relationships'] += 1
    
    # 避免API限流，每次请求后等待
    time.sleep(1)

# 打印统计信息
print("\n" + "=" * 80)
print("数据处理完成！")
print("=" * 80)
print(f"\n统计信息:")
print(f"  - 目标基因数: {stats['total_genes']}")
print(f"  - 成功处理: {stats['processed_genes']}")
print(f"  - 处理失败: {stats['failed_genes']}")
print(f"  - 找到的蛋白质: {stats['found_proteins']}")
print(f"  - 新创建的ENCODES关系: {stats['created_relationships']}")
print(f"  - 跳过的重复关系: {stats['skipped_relationships']}")

# 验证结果
print("\n" + "=" * 80)
print("验证数据库状态")
print("=" * 80)

# 查询基因节点总数
gene_count = graph.run("MATCH (g:Gene) RETURN count(g) as count").data()[0]['count']
print(f"\n数据库中基因节点总数: {gene_count}")

# 查询ENCODES关系总数
encodes_count = graph.run("MATCH ()-[r:ENCODES]->() RETURN count(r) as count").data()[0]['count']
print(f"数据库中ENCODES关系总数: {encodes_count}")

# 查询示例
print("\n示例：前10个基因-蛋白质编码关系:")
sample_query = """
MATCH (g:Gene)-[r:ENCODES]->(p:Protein)
RETURN g.name as gene, g.full_name as gene_full, p.name as protein, p.uniprot_id as uniprot
ORDER BY g.name
LIMIT 10
"""
results = graph.run(sample_query).data()
for result in results:
    print(f"  • {result['gene']} ({result['gene_full'][:50]}...)")
    print(f"    → ENCODES → {result['protein']}")
    print(f"       UniProt: {result['uniprot']}")
    print()

print("=" * 80)
print("✅ 基因-蛋白质编码关系导入完成！")
print("=" * 80)
print("\n现在图谱包含更完整的生物学关系网络：")
print("  Drug → TARGETS → Protein ← ENCODES ← Gene")
print("\n建议搜索关键词: EGFR, TP53, BRCA1, KRAS, BRAF")
