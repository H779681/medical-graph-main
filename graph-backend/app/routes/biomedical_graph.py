from flask import Blueprint, jsonify, request
from app.services.neo4j_service import Neo4jService

bp = Blueprint('biomedical_graph', __name__, url_prefix='/api/graph')

neo4j_service = Neo4jService()


@bp.route('/search', methods=['GET'])
def search_entities():
    """搜索生物医学实体（支持多类型过滤）"""
    try:
        keyword = request.args.get('keyword', '')
        entity_types = request.args.getlist('entity_types')  # 获取实体类型列表
        limit = request.args.get('limit', 50, type=int)
        
        if not keyword:
            return jsonify({
                'success': False,
                'error': '请输入搜索关键词'
            }), 400

        # 构建动态查询，支持实体类型过滤
        type_filter = ''
        if entity_types:
            type_list = ', '.join([f"'{t}'" for t in entity_types])
            type_filter = f'AND any(label IN labels(n) WHERE label IN [{type_list}])'
        
        query = f"""
        MATCH (n)
        WHERE toLower(n.name) CONTAINS toLower($keyword)
        {type_filter}
        WITH n
        LIMIT $limit
        OPTIONAL MATCH (n)-[r]-(m)
        RETURN n, collect(DISTINCT r) as rels, collect(DISTINCT m) as neighbors
        """
        
        result = neo4j_service.graph.run(query, keyword=keyword, limit=limit).data()
        
        # 格式化结果
        nodes = []
        links = []
        node_ids = set()
        
        for record in result:
            node = record['n']
            node_id = node.identity
            
            if node_id not in node_ids:
                nodes.append({
                    'id': node_id,
                    'name': node.get('name', ''),
                    'type': list(node.labels)[0] if node.labels else 'Unknown',
                    'description': node.get('description', ''),
                    'properties': {k: v for k, v in dict(node).items() if k != 'name'}
                })
                node_ids.add(node_id)
            
            # 添加关系和邻居节点
            for rel in record['rels']:
                if rel:
                    for neighbor in record['neighbors']:
                        if neighbor and neighbor.identity != node_id:
                            if neighbor.identity not in node_ids:
                                nodes.append({
                                    'id': neighbor.identity,
                                    'name': neighbor.get('name', ''),
                                    'type': list(neighbor.labels)[0] if neighbor.labels else 'Unknown',
                                    'description': neighbor.get('description', ''),
                                    'properties': {k: v for k, v in dict(neighbor).items() if k != 'name'}
                                })
                                node_ids.add(neighbor.identity)
                            
                            links.append({
                                'source': node_id,
                                'target': neighbor.identity,
                                'type': type(rel).__name__.upper(),  # 统一转换为大写，与前端配置保持一致
                                'properties': dict(rel)
                            })
        
        return jsonify({
            'success': True,
            'data': {
                'nodes': nodes,
                'links': links
            }
        })
    except Exception as e:
        print(f"搜索实体时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/node/<int:node_id>/neighbors', methods=['GET'])
def get_node_neighbors(node_id):
    """获取节点的k跳邻居"""
    try:
        depth = request.args.get('depth', 1, type=int)
        relation_types = request.args.getlist('relation_types')
        
        # 限制深度在合理范围内
        depth = min(depth, 3)
        
        # 构建关系类型过滤
        rel_filter = ''
        if relation_types:
            rel_pattern = '|'.join([f':{rt}' for rt in relation_types])
            rel_filter = f'{rel_pattern}'
        
        query = f"""
        MATCH path = (center)-[r{rel_filter}*1..{depth}]-(neighbor)
        WHERE id(center) = $node_id
        WITH DISTINCT neighbor, r, relationships(path) as rels
        RETURN neighbor, r, rels
        """
        
        result = neo4j_service.graph.run(query, node_id=node_id).data()
        
        # 格式化结果
        nodes = []
        links = []
        node_ids = set()
        
        # 先添加中心节点
        center_query = "MATCH (n) WHERE id(n) = $node_id RETURN n"
        center_result = neo4j_service.graph.run(center_query, node_id=node_id).data()
        if center_result:
            center_node = center_result[0]['n']
            nodes.append({
                'id': center_node.identity,
                'name': center_node.get('name', ''),
                'type': list(center_node.labels)[0] if center_node.labels else 'Unknown',
                'description': center_node.get('description', ''),
                'properties': {k: v for k, v in dict(center_node).items() if k != 'name'}
            })
            node_ids.add(center_node.identity)
        
        # 处理邻居节点和关系
        for record in result:
            neighbor = record['neighbor']
            rel = record['r']
            
            if neighbor and neighbor.identity not in node_ids:
                nodes.append({
                    'id': neighbor.identity,
                    'name': neighbor.get('name', ''),
                    'type': list(neighbor.labels)[0] if neighbor.labels else 'Unknown',
                    'description': neighbor.get('description', ''),
                    'properties': {k: v for k, v in dict(neighbor).items() if k != 'name'}
                })
                node_ids.add(neighbor.identity)
            
            if rel:
                links.append({
                    'source': rel.start_node.identity,
                    'target': rel.end_node.identity,
                    'type': type(rel).__name__.upper(),  # 统一转换为大写，与前端配置保持一致
                    'properties': dict(rel)
                })
        
        return jsonify({
            'success': True,
            'data': {
                'nodes': nodes,
                'links': links
            }
        })
    except Exception as e:
        print(f"获取节点邻居时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/paths', methods=['GET'])
def find_paths():
    """查找两个实体之间的路径"""
    try:
        source_id = request.args.get('source_id', type=int)
        target_id = request.args.get('target_id', type=int)
        max_depth = request.args.get('max_depth', 5, type=int)
        
        if not source_id or not target_id:
            return jsonify({
                'success': False,
                'error': '请提供起点和终点ID'
            }), 400
        
        max_depth = min(max_depth, 6)  # 限制最大深度
        
        query = """
        MATCH path = shortestPath((source)-[*1..$max_depth]-(target))
        WHERE id(source) = $source_id AND id(target) = $target_id
        RETURN path
        LIMIT 5
        """
        
        result = neo4j_service.graph.run(query, source_id=source_id, target_id=target_id, max_depth=max_depth).data()
        
        paths = []
        for record in result:
            path = record['path']
            path_nodes = []
            path_links = []
            node_ids = set()
            
            # 提取路径中的节点
            for node in path.nodes:
                if node.identity not in node_ids:
                    path_nodes.append({
                        'id': node.identity,
                        'name': node.get('name', ''),
                        'type': list(node.labels)[0] if node.labels else 'Unknown',
                        'description': node.get('description', '')
                    })
                    node_ids.add(node.identity)
            
            # 提取路径中的关系
            for rel in path.relationships:
                path_links.append({
                    'source': rel.start_node.identity,
                    'target': rel.end_node.identity,
                    'type': type(rel).__name__.upper()  # 统一转换为大写，与前端配置保持一致
                })
            
            paths.append({
                'nodes': path_nodes,
                'links': path_links,
                'length': len(path.relationships)
            })
        
        return jsonify({
            'success': True,
            'data': {
                'paths': paths,
                'count': len(paths)
            }
        })
    except Exception as e:
        print(f"查找路径时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/subgraph', methods=['POST'])
def get_subgraph():
    """获取诱导子图"""
    try:
        data = request.get_json()
        node_ids = data.get('node_ids', [])
        relation_filters = data.get('relation_filters', {})
        
        if not node_ids:
            return jsonify({
                'success': False,
                'error': '请提供节点ID列表'
            }), 400
        
        # 构建关系类型过滤
        rel_filter = ''
        if relation_filters.get('types'):
            rel_pattern = '|'.join([f':{rt}' for rt in relation_filters['types']])
            rel_filter = rel_pattern
        
        query = f"""
        MATCH (n)
        WHERE id(n) IN $node_ids
        WITH collect(n) as nodes
        UNWIND nodes as n1
        UNWIND nodes as n2
        MATCH (n1)-[r{rel_filter}]-(n2)
        WHERE id(n1) < id(n2)
        RETURN n1, r, n2
        """
        
        result = neo4j_service.graph.run(query, node_ids=node_ids).data()
        
        # 格式化结果
        nodes = []
        links = []
        node_ids_set = set()
        
        for record in result:
            for node in [record['n1'], record['n2']]:
                if node.identity not in node_ids_set:
                    nodes.append({
                        'id': node.identity,
                        'name': node.get('name', ''),
                        'type': list(node.labels)[0] if node.labels else 'Unknown',
                        'description': node.get('description', '')
                    })
                    node_ids_set.add(node.identity)
            
            rel = record['r']
            if rel:
                links.append({
                    'source': rel.start_node.identity,
                    'target': rel.end_node.identity,
                    'type': type(rel).__name__.upper(),  # 统一转换为大写，与前端配置保持一致
                    'properties': dict(rel)
                })
        
        return jsonify({
            'success': True,
            'data': {
                'nodes': nodes,
                'links': links
            }
        })
    except Exception as e:
        print(f"获取子图时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/entity/<string:entity_type>/<string:entity_id>', methods=['GET'])
def get_entity_detail(entity_type, entity_id):
    """获取实体详细信息"""
    try:
        query = f"""
        MATCH (n:{entity_type})
        WHERE n.name = $entity_id OR n.drugbank_id = $entity_id OR n.symbol = $entity_id OR n.uniprot_id = $entity_id
        RETURN n
        LIMIT 1
        """
        
        result = neo4j_service.graph.run(query, entity_id=entity_id).data()
        
        if not result:
            return jsonify({
                'success': False,
                'error': '未找到该实体'
            }), 404
        
        entity = result[0]['n']
        
        # 统计关联关系
        stats_query = """
        MATCH (n)-[r]-(m)
        WHERE id(n) = $node_id
        RETURN type(r) as rel_type, count(r) as count, 
               collect(DISTINCT {name: m.name, type: labels(m)[0]})[..5] as examples
        """
        stats_result = neo4j_service.graph.run(stats_query, node_id=entity.identity).data()
        
        relations_stats = []
        for stat in stats_result:
            relations_stats.append({
                'type': stat['rel_type'],
                'count': stat['count'],
                'examples': stat['examples']
            })
        
        return jsonify({
            'success': True,
            'data': {
                'id': entity.identity,
                'name': entity.get('name', ''),
                'type': list(entity.labels)[0],
                'properties': {k: v for k, v in dict(entity).items() if k != 'name'},
                'relations_stats': relations_stats
            }
        })
    except Exception as e:
        print(f"获取实体详情时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
