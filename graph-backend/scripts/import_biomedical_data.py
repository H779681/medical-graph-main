"""
生物医学数据ETL脚本
从NCBI Gene、UniProt等数据源导入基因和蛋白质数据到Neo4j
"""

from py2neo import Graph, Node, Relationship
import requests
import time
import json
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Neo4j连接配置
NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'password')

# 初始化Neo4j连接
graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


class NCBIGeneETL:
    """NCBI Gene数据ETL"""
    
    def __init__(self):
        self.api_key = os.getenv('NCBI_API_KEY', '')
        self.base_url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils'
    
    def extract(self, gene_symbols):
        """从NCBI API获取基因数据"""
        print(f"正在从NCBI获取 {len(gene_symbols)} 个基因的数据...")
        
        genes_data = []
        for symbol in gene_symbols:
            try:
                # 搜索基因
                search_url = f"{self.base_url}/esearch.fcgi"
                params = {
                    'db': 'gene',
                    'term': f'{symbol}[Gene Name]',
                    'retmode': 'json',
                    'api_key': self.api_key if self.api_key else ''
                }
                
                response = requests.get(search_url, params=params)
                result = response.json()
                
                if result['esearchresult']['count'] > '0':
                    gene_id = result['esearchresult']['idlist'][0]
                    
                    # 获取基因详细信息
                    summary_url = f"{self.base_url}/esummary.fcgi"
                    params = {
                        'db': 'gene',
                        'id': gene_id,
                        'retmode': 'json',
                        'api_key': self.api_key if self.api_key else ''
                    }
                    
                    response = requests.get(summary_url, params=params)
                    gene_info = response.json()['result'][gene_id]
                    
                    genes_data.append({
                        'symbol': gene_info.get('name', symbol),
                        'entrez_id': gene_id,
                        'full_name': gene_info.get('description', ''),
                        'chromosome': gene_info.get('chromosome', ''),
                        'description': gene_info.get('summary', ''),
                        'aliases': gene_info.get('otheraliases', '').split('|') if gene_info.get('otheraliases') else []
                    })
                    
                    print(f"  ✓ 获取基因: {symbol}")
                else:
                    print(f"  ✗ 未找到基因: {symbol}")
                
                # 遵守API速率限制
                time.sleep(0.3)
                
            except Exception as e:
                print(f"  ✗ 获取基因 {symbol} 失败: {str(e)}")
        
        return genes_data
    
    def load(self, genes_data):
        """将基因数据导入Neo4j"""
        print(f"\n正在导入 {len(genes_data)} 个基因到Neo4j...")
        
        for gene_data in genes_data:
            try:
                # 创建或更新基因节点
                query = """
                MERGE (g:Gene {symbol: $symbol})
                ON CREATE SET 
                    g.entrez_id = $entrez_id,
                    g.full_name = $full_name,
                    g.chromosome = $chromosome,
                    g.description = $description,
                    g.aliases = $aliases,
                    g.created_at = timestamp()
                ON MATCH SET
                    g.entrez_id = $entrez_id,
                    g.full_name = $full_name,
                    g.chromosome = $chromosome,
                    g.description = $description,
                    g.aliases = $aliases,
                    g.updated_at = timestamp()
                RETURN g
                """
                
                graph.run(query, **gene_data)
                print(f"  ✓ 导入基因: {gene_data['symbol']}")
                
            except Exception as e:
                print(f"  ✗ 导入基因 {gene_data['symbol']} 失败: {str(e)}")
        
        print("基因数据导入完成！\n")


class UniProtProteinETL:
    """UniProt蛋白质数据ETL"""
    
    def __init__(self):
        self.base_url = 'https://rest.uniprot.org/uniprotkb/search'
    
    def extract(self, gene_symbols):
        """从UniProt API获取蛋白质数据"""
        print(f"正在从UniProt获取 {len(gene_symbols)} 个基因对应的蛋白质数据...")
        
        proteins_data = []
        for symbol in gene_symbols:
            try:
                # 查询蛋白质
                params = {
                    'query': f'gene:{symbol}',
                    'format': 'json',
                    'fields': 'accession,id,gene_names,protein_name,function,subcellular_location,organism_name'
                }
                
                response = requests.get(self.base_url, params=params)
                result = response.json()
                
                if result.get('results'):
                    for item in result['results'][:5]:  # 只取前5个结果
                        protein_info = {
                            'uniprot_id': item.get('primaryAccession', ''),
                            'name': item.get('proteinDescription', {}).get('recommendedName', {}).get('fullName', {}).get('value', ''),
                            'gene_symbol': symbol,
                            'function': item.get('comments', [{}])[0].get('texts', [{}])[0].get('value', '') if item.get('comments') else '',
                            'subcellular_location': '',
                            'organism': item.get('organism', {}).get('scientificName', '')
                        }
                        
                        # 提取亚细胞定位
                        for comment in item.get('comments', []):
                            if comment.get('commentType') == 'SUBCELLULAR LOCATION':
                                protein_info['subcellular_location'] = comment.get('texts', [{}])[0].get('value', '')
                                break
                        
                        proteins_data.append(protein_info)
                        print(f"  ✓ 获取蛋白质: {protein_info['name'][:50]}")
                
                # 遵守API速率限制
                time.sleep(1)
                
            except Exception as e:
                print(f"  ✗ 获取基因 {symbol} 的蛋白质失败: {str(e)}")
        
        return proteins_data
    
    def load(self, proteins_data):
        """将蛋白质数据导入Neo4j"""
        print(f"\n正在导入 {len(proteins_data)} 个蛋白质到Neo4j...")
        
        for protein_data in proteins_data:
            try:
                # 创建或更新蛋白质节点
                query = """
                MERGE (p:Protein {uniprot_id: $uniprot_id})
                ON CREATE SET 
                    p.name = $name,
                    p.gene_symbol = $gene_symbol,
                    p.function = $function,
                    p.subcellular_location = $subcellular_location,
                    p.organism = $organism,
                    p.created_at = timestamp()
                ON MATCH SET
                    p.name = $name,
                    p.gene_symbol = $gene_symbol,
                    p.function = $function,
                    p.subcellular_location = $subcellular_location,
                    p.organism = $organism,
                    p.updated_at = timestamp()
                RETURN p
                """
                
                graph.run(query, **protein_data)
                print(f"  ✓ 导入蛋白质: {protein_data['name'][:50]}")
                
            except Exception as e:
                print(f"  ✗ 导入蛋白质 {protein_data['name']} 失败: {str(e)}")
        
        print("蛋白质数据导入完成！\n")
    
    def create_encodes_relationships(self, gene_symbols):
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


def import_sample_data():
    """导入示例数据（用于测试）"""
    print("=" * 60)
    print("开始导入生物医学示例数据")
    print("=" * 60)
    
    # 示例基因列表
    sample_genes = [
        'EGFR', 'ALK', 'ROS1', 'BRAF', 'KRAS', 
        'TP53', 'BRCA1', 'BRCA2', 'MYC', 'VEGFA'
    ]
    
    # 1. 导入基因数据
    gene_etl = NCBIGeneETL()
    genes_data = gene_etl.extract(sample_genes)
    gene_etl.load(genes_data)
    
    # 2. 导入蛋白质数据
    protein_etl = UniProtProteinETL()
    proteins_data = protein_etl.extract(sample_genes)
    protein_etl.load(proteins_data)
    
    # 3. 创建ENCODES关系
    protein_etl.create_encodes_relationships(sample_genes)
    
    print("=" * 60)
    print("生物医学数据导入完成！")
    print("=" * 60)


if __name__ == '__main__':
    import_sample_data()
