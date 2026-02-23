#!/usr/bin/env node
/**
 * Feishu Doc Manager - 飞书文档管理工具
 * 用法: node feishu_doc.js <action> [args]
 * 
 * 示例:
 *   node feishu_doc.js create "我的文档"
 *   node feishu_doc.js get doc_token
 *   node feishu_doc.js list-wiki
 */

const https = require('https');

// 配置
const CONFIG = {
  appId: 'cli_a901fa3739b89bd6',
  appSecret: 'acK34vv46ll9goNOS8AhUgz0H7C15AiB',
  baseUrl: 'open.feishu.cn'
};

// 工具函数：发送 HTTP 请求
function request(path, method = 'GET', data = null) {
  return new Promise((resolve, reject) => {
    const options = {
      hostname: CONFIG.baseUrl,
      path: path,
      method: method,
      headers: {
        'Content-Type': 'application/json'
      }
    };

    if (data && data.token) {
      options.headers['Authorization'] = `Bearer ${data.token}`;
      delete data.token;
    }

    const req = https.request(options, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        try {
          resolve(JSON.parse(body));
        } catch {
          resolve(body);
        }
      });
    });

    req.on('error', reject);
    if (data) req.write(JSON.stringify(data));
    req.end();
  });
}

// 获取 Token
async function getToken() {
  const result = await request('/open-apis/auth/v3/app_access_token/internal', 'POST', {
    app_id: CONFIG.appId,
    app_secret: CONFIG.appSecret
  });
  return result.app_access_token;
}

// 创建文档
async function createDoc(title) {
  const token = await getToken();
  return await request('/open-apis/docx/v1/documents', 'POST', {
    token: token,
    title: title
  });
}

// 获取文档内容
async function getDocContent(docToken) {
  const token = await getToken();
  return await request(`/open-apis/docx/v1/documents/${docToken}/content`, 'GET', { token });
}

// 列出知识库
async function listWikiSpaces() {
  const token = await getToken();
  return await request('/open-apis/wiki/v2/spaces', 'GET', { token });
}

// 获取知识库节点
async function getWikiNodes(spaceId) {
  const token = await getToken();
  return await request(`/open-apis/wiki/v2/spaces/${spaceId}/nodes`, 'GET', { token });
}

// 主函数
async function main() {
  const [,, action, ...args] = process.argv;

  try {
    switch (action) {
      case 'create':
        if (!args[0]) {
          console.error('❌ 请提供文档标题');
          process.exit(1);
        }
        const doc = await createDoc(args[0]);
        console.log(JSON.stringify(doc, null, 2));
        break;

      case 'get':
        if (!args[0]) {
          console.error('❌ 请提供 doc_token');
          process.exit(1);
        }
        const content = await getDocContent(args[0]);
        console.log(JSON.stringify(content, null, 2));
        break;

      case 'list-wiki':
        const spaces = await listWikiSpaces();
        console.log(JSON.stringify(spaces, null, 2));
        break;

      case 'wiki-nodes':
        if (!args[0]) {
          console.error('❌ 请提供 space_id');
          process.exit(1);
        }
        const nodes = await getWikiNodes(args[0]);
        console.log(JSON.stringify(nodes, null, 2));
        break;

      default:
        console.log(`
📄 Feishu Doc Manager - 飞书文档管理工具

用法: node feishu_doc.js <action> [args]

Actions:
  create <title>           创建文档
  get <doc_token>          获取文档内容
  list-wiki                列出知识库空间
  wiki-nodes <space_id>    获取知识库节点

示例:
  node feishu_doc.js create "测试文档"
  node feishu_doc.js list-wiki
        `);
    }
  } catch (err) {
    console.error('❌ Error:', err.message);
    process.exit(1);
  }
}

main();
