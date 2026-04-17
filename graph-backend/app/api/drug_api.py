from flask import Blueprint, jsonify, request
from app.services.neo4j_service import Neo4jService

bp = Blueprint('drug_api', __name__)
neo4j_service = Neo4jService()

@bp.route('/drugs', methods=['GET'])
def get_drugs():
    """获取药物列表，支持分页和搜索"""
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search_term = request.args.get('search', '', type=str).strip()

        print(f"[DEBUG] 接收到的参数: page={page}, per_page={per_page}, search='{search_term}'")

        # 如果 per_page <= 0 或 >= 10000，则返回所有数据（不限制）
        return_all = per_page <= 0 or per_page >= 10000
        
        if not return_all:
            # 限制每页数量
            if per_page > 100:
                per_page = 100
            # 计算偏移量
            offset = (page - 1) * per_page
        else:
            per_page = 100000  # 设置一个很大的值
            offset = 0
            print("[DEBUG] 返回所有数据（无分页限制）")

        # 构建基础查询
        query = """
        MATCH (d:Drug)
        """

        # 添加条件
        conditions = []
        params = {}

        if search_term:
            # 使用 toLower() 进行不区分大小写的搜索
            # 搜索字段：name, indication, therapeutic_categories, targets, description
            conditions.append("""(
                toLower(d.name) CONTAINS toLower($search) OR 
                toLower(d.indication) CONTAINS toLower($search) OR 
                toLower(d.therapeutic_categories) CONTAINS toLower($search) OR 
                toLower(d.targets) CONTAINS toLower($search) OR
                toLower(d.description) CONTAINS toLower($search)
            )""")
            params['search'] = search_term
            print(f"[DEBUG] 搜索条件已添加: {search_term}")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        # 添加排序和分页
        query += """
        RETURN d
        ORDER BY d.name
        SKIP $offset
        LIMIT $per_page
        """
        params['offset'] = offset
        params['per_page'] = per_page

        print(f"[DEBUG] 执行查询: {query[:200]}...")  # 只打印前200字符
        print(f"[DEBUG] 查询参数: {params}")

        # 执行查询
        result = neo4j_service.graph.run(query, **params).data()
        
        print(f"[DEBUG] 查询结果数量: {len(result)}")

        # 获取总数（用于分页）
        count_query = """
        MATCH (d:Drug)
        """

        if conditions:
            count_query += " WHERE " + " AND ".join(conditions)

        count_query += " RETURN count(d) as total"
        count_params = {k: v for k, v in params.items() if k not in ['offset', 'per_page']}
        count_result = neo4j_service.graph.run(count_query, **count_params).data()
        total = count_result[0]['total'] if count_result else 0
        
        print(f"[DEBUG] 总记录数: {total}")

        # 格式化结果
        drugs = []
        for record in result:
            drug = record['d']
            
            # 处理 groups 字段 - 数据库中已经是数组格式
            groups = drug.get('groups', [])
            
            # 确保groups是列表（兼容旧数据）
            if isinstance(groups, str):
                # 如果是分号分隔的字符串，转换为列表
                groups = [g.strip() for g in groups.split(';') if g.strip()]
            elif not isinstance(groups, list):
                # 如果既不是字符串也不是列表，设为空列表
                groups = []
            
            # drug_groups 字段（保持与groups一致）
            drug_groups = groups
            
            drugs.append({
                'drugbank_id': drug.get('drugbank_id', ''),
                'name': drug.get('name', ''),
                'indication': drug.get('indication', ''),
                'targets': drug.get('targets', ''),
                'therapeutic_categories': drug.get('therapeutic_categories', ''),
                'description': drug.get('description', ''),
                'groups': groups,  # 直接返回数组
                'drug_groups': drug_groups,  # 直接返回数组
                'cas_number': drug.get('cas_number', ''),
                'unii': drug.get('unii', ''),
                'approval_status': drug.get('approval_status', ''),
                'atc_level1': drug.get('atc_level1', ''),
                'fda_approved': drug.get('fda_approved', ''),
                'uniprot_ids': drug.get('uniprot_ids', ''),
                'withdrawn_reason': drug.get('withdrawn_reason', '')
            })
        
        print(f"[DEBUG] 返回药物数量: {len(drugs)}")
        if drugs:
            print(f"[DEBUG] 第一个药物示例: {drugs[0]['name']}, groups: {drugs[0]['groups']}")

        return jsonify({
            'success': True,
            'data': {
                'drugs': drugs,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': total,
                    'pages': (total + per_page - 1) // per_page if per_page > 0 else 0
                }
            }
        })
    except Exception as e:
        print(f"[ERROR] 获取药物列表时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/drugs/<drug_id>', methods=['GET'])
def get_drug_detail(drug_id):
    """获取药物详细信息"""
    try:
        query = """
        MATCH (d:Drug {drugbank_id: $drug_id})
        RETURN d
        """
        result = neo4j_service.graph.run(query, drug_id=drug_id).data()

        if not result:
            return jsonify({
                'success': False,
                'error': '未找到该药物'
            }), 404

        drug = result[0]['d']
        drug_detail = {
            'drugbank_id': drug.get('drugbank_id', ''),
            'name': drug.get('name', ''),
            'indication': drug.get('indication', ''),
            'targets': drug.get('targets', ''),
            'groups': drug.get('groups', []),
            'drug_groups': drug.get('drug_groups', []),
            'therapeutic_categories': drug.get('therapeutic_categories', ''),
            'state': drug.get('state', ''),
            'description': drug.get('description', ''),
            'synonyms': drug.get('synonyms', []),
            'external_identifiers': drug.get('external_identifiers', []),
            'mechanism_of_action': drug.get('mechanism_of_action', ''),
            'toxicity': drug.get('toxicity', ''),
            'metabolism': drug.get('metabolism', ''),
            'half_life': drug.get('half_life', ''),
            'clinical_trials': drug.get('clinical_trials', []),
            'approval_info': drug.get('approval_info', {}),
            'created_at': drug.get('created_at', ''),
            'updated_at': drug.get('updated_at', '')
        }

        # 获取相关疾病
        disease_query = """
        MATCH (d:Drug {drugbank_id: $drug_id})-[:common_drug|recommand_drug]->(disease:Disease)
        RETURN disease
        """
        disease_result = neo4j_service.graph.run(disease_query, drug_id=drug_id).data()
        related_diseases = [record['disease'].get('name', '') for record in disease_result]
        drug_detail['related_diseases'] = related_diseases

        return jsonify({
            'success': True,
            'data': drug_detail
        })
    except Exception as e:
        print(f"获取药物详情时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/drugs/search', methods=['GET'])
def search_drugs():
    """搜索药物，支持多种搜索条件"""
    try:
        keyword = request.args.get('keyword', '')
        limit = request.args.get('limit', 10, type=int)

        if not keyword:
            return jsonify({
                'success': False,
                'error': '请提供搜索关键词'
            }), 400

        # 搜索药物名称、适应症和靶点
        query = """
        MATCH (d:Drug)
        WHERE d.name CONTAINS $keyword OR 
              d.indication CONTAINS $keyword OR
              d.targets CONTAINS $keyword OR
              d.therapeutic_categories CONTAINS $keyword
        RETURN d
        LIMIT $limit
        """

        result = neo4j_service.graph.run(query, keyword=keyword, limit=limit).data()

        drugs = []
        for record in result:
            drug = record['d']
            drugs.append({
                'drugbank_id': drug.get('drugbank_id', ''),
                'name': drug.get('name', ''),
                'indication': drug.get('indication', ''),
                'targets': drug.get('targets', ''),
                'groups': drug.get('groups', []),
                'therapeutic_categories': drug.get('therapeutic_categories', '')
            })

        return jsonify({
            'success': True,
            'data': drugs
        })
    except Exception as e:
        print(f"搜索药物时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
