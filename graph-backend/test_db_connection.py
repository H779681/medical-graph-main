"""测试Neo4j数据库连接"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.neo4j_service import Neo4jService
from app.config import Config

def test_connection():
    """测试数据库连接"""
    print("=" * 60)
    print("Neo4j 数据库连接测试")
    print("=" * 60)
    
    # 显示配置信息
    print(f"\n配置信息:")
    print(f"  URI: bolt://127.0.0.1:{Config.NEO4J_BOLT_PORT}")
    print(f"  用户名: {Config.NEO4J_USER}")
    print(f"  数据库: {Config.NEO4J_DATABASE}")
    
    try:
        print("\n正在连接数据库...")
        service = Neo4jService()
        print("✅ 数据库连接成功!")
        
        # 获取统计信息
        print("\n正在获取统计信息...")
        entity_count = service.get_entity_count()
        relation_count = service.get_relation_count()
        
        print(f"\n数据统计:")
        print(f"  实体总数: {entity_count}")
        print(f"  关系总数: {relation_count}")
        
        # 获取各类实体数量
        print("\n各类型实体数量:")
        for entity_type in Config.ENTITY_TYPES.keys():
            count = service.graph.run(f"MATCH (n:{entity_type}) RETURN count(n) as count").data()[0]['count']
            print(f"  {entity_type}: {count}")
        
        # 特别检查Drug节点
        drug_count = service.graph.run("MATCH (d:Drug) RETURN count(d) as count").data()[0]['count']
        print(f"\n💊 Drug节点数量: {drug_count}")
        
        if drug_count > 0:
            # 获取一个示例药物
            sample = service.graph.run("MATCH (d:Drug) RETURN d.name, d.drugbank_id LIMIT 1").data()
            if sample:
                print(f"  示例: {sample[0]['d.name']} ({sample[0]['d.drugbank_id']})")
        
        print("\n" + "=" * 60)
        print("✅ 所有测试通过!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ 数据库连接失败!")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        print("\n可能的原因:")
        print("  1. Neo4j服务未启动")
        print("  2. 端口配置错误(默认7687)")
        print("  3. 用户名或密码错误")
        print("  4. 防火墙阻止连接")
        print("\n解决方法:")
        print("  1. 检查Docker容器状态: docker ps | findstr neo4j")
        print("  2. 重启Neo4j容器: docker restart neo4j_docker-neo4j-1")
        print("  3. 检查配置文件: app/config.py")
        print("=" * 60)
        return False

if __name__ == "__main__":
    test_connection()
