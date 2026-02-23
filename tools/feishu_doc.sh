  #!/bin/bash
#
# Feishu Doc Helper - 飞书文档操作助手
# 用法: source feishu_doc.sh
#

# 从 .env 加载配置
export $(grep -v '^#' /root/.openclaw/.env | xargs)

# 获取文档应用 Token
get_doc_token() {
    curl -s -X POST "https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal" \
      -H "Content-Type: application/json" \
      -d "{
        \"app_id\": \"$FEISHU_DOC_APP_ID\",
        \"app_secret\": \"$FEISHU_DOC_APP_SECRET\"
      }" | jq -r '.app_access_token'
}

# 创建文档
create_doc() {
    local title="$1"
    local token=$(get_doc_token)
    
    curl -s -X POST "https://open.feishu.cn/open-apis/docx/v1/documents" \
      -H "Authorization: Bearer $token" \
      -H "Content-Type: application/json" \
      -d "{\"title\": \"$title\"}"
}

# 获取文档内容
get_doc_content() {
    local doc_token="$1"
    local token=$(get_doc_token)
    
    curl -s -X GET "https://open.feishu.cn/open-apis/docx/v1/documents/$doc_token/content" \
      -H "Authorization: Bearer $token"
}

# 添加文档协作者
add_doc_collaborator() {
    local doc_token="$1"
    local user_id="$2"
    local perm="${3:-edit}"  # view, edit, full_access
    local token=$(get_doc_token)
    
    curl -s -X POST "https://open.feishu.cn/open-apis/drive/v1/permissions/$doc_token/public?type=docx" \
      -H "Authorization: Bearer $token" \
      -H "Content-Type: application/json" \
      -d "{
        \"member_type\": \"openid\",
        \"member_id\": \"$user_id\",
        \"perm\": \"$perm\"
      }"
}

# 获取知识库列表
list_wiki_spaces() {
    local token=$(get_doc_token)
    
    curl -s -X GET "https://open.feishu.cn/open-apis/wiki/v2/spaces" \
      -H "Authorization: Bearer $token"
}

# 在知识库中创建节点
create_wiki_node() {
    local space_id="$1"
    local parent_node_token="$2"
    local title="$3"
    local node_type="${4:-origin}"  # origin:文档, shortcut:快捷方式
    local token=$(get_doc_token)
    
    curl -s -X POST "https://open.feishu.cn/open-apis/wiki/v2/spaces/$space_id/nodes" \
      -H "Authorization: Bearer $token" \
      -H "Content-Type: application/json" \
      -d "{
        \"parent_node_token\": \"$parent_node_token\",
        \"node_type\": \"$node_type\",
        \"title\": \"$title\"
      }"
}

echo "✅ Feishu Doc Helper 已加载"
echo "可用函数:"
echo "  create_doc <标题>              - 创建文档"
echo "  get_doc_content <doc_token>    - 获取文档内容"
echo "  add_doc_collaborator <doc_token> <user_id> [perm]  - 添加协作者"
echo "  list_wiki_spaces               - 列出知识库空间"
echo "  create_wiki_node <space_id> <parent_token> <title> - 创建知识库节点"
