# HTTP 接口

[项目首页](../README.md) · [OCS 配置](usage.md#默认配置) · [题库内容与匹配规则](#题库内容与匹配规则) · [服务源码](../ocs_bank/bank_server.py)

服务默认监听 `http://127.0.0.1:18651`，仅提供本机只读查询。接口无需登录，本机其他程序也可以调用。请先启动[桌面程序](usage.md#启动与连接)或[命令行服务](development.md#命令行服务)。

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET / HEAD | `/health` | 服务标识、版本、题量和可查询数量 |
| GET / HEAD | `/`、`/index.html` | 同健康检查 |
| GET / HEAD | `/search` | 题干、题型与选项查询 |
| GET / HEAD | `/ocs-config` | 返回当前端口对应的 OCS 配置数组 |

`HEAD` 只返回状态码和响应头。`Host` 中的主机名须为 `127.0.0.1` 或 `localhost`，否则返回 403。未知路径返回 404。

## 查询参数

使用 `GET /search` 查询题目，参数放在 URL 查询字符串中。

| 参数 | 必需 | 说明 |
| --- | --- | --- |
| `title` | 是 | 完整题干，使用 URL 编码 |
| `type` | 否 | `single` / `multiple` / `judgement` / `completion` |
| `options` | 否 | 换行分隔的完整选项，建议包含选项文本 |

## Python 示例

```python
import json
from urllib.parse import urlencode
from urllib.request import ProxyHandler, build_opener

query = urlencode({
    "title": "伦理是处理人与人、人与社会、( )相互关系时应遵循的道理和准则。",
    "type": "single"
})
with build_opener(ProxyHandler({})).open(
    "http://127.0.0.1:18651/search?" + query, timeout=5
) as response:
    print(json.load(response))
```

## 返回结果

上述请求命中时，服务返回以下 JSON。

```json
{
  "code": 1,
  "msg": "找到匹配答案",
  "results": [
    {
      "id": "53463",
      "question": "伦理是处理人与人、人与社会、( )相互关系时应遵循的道理和准则。",
      "answer": "人与自然",
      "chapter": "1.1.1",
      "answer_source": "graded_answer"
    }
  ]
}
```

未命中或题干存在歧义时，HTTP 状态码仍为 200，`code` 为 0，`results` 为空数组。可通过 `msg` 区分原因。下面是题库中没有匹配项时的响应。

```json
{"code": 0, "msg": "未找到匹配题目", "results": []}
```

## 题库内容与匹配规则

| 题型 | 数量 | 内部类型 |
| --- | ---: | --- |
| 单选题 | 71 | `single` |
| 多选题 | 36 | `multiple` |
| 判断题 | 17 | `judgement` |
| 填空题 | 26 | `completion` |
| 合计 | **150** | |

内置题库 [`ocs_bank/data/seed.json`](../ocs_bank/data/seed.json) 包含题目、选项、答案和章节信息。题库为个人整理资料，供学习参考，使用时请结合课程内容核对。

### 匹配过程

- 对题干进行 Unicode NFKC 规范化，支持“1. 【单选题】”和“【单选题】1.”两种前缀顺序，去除末尾分值（如“（1 分）”），并忽略非字母数字字符。句点后紧跟数字时视为小数，保留整数部分。数字开头的题干可使用“1、”或在题号的句点后加空格。
- 对规范化后的题干做精确匹配。
- 调用方提供有效题型时按题型筛选。
- 提供选项时比较选项文本集合，支持 `A.`、`A、` 等常见前缀和选项乱序。
- `undefined`、`null` 以及未替换的选项占位符按空选项处理，兼容 OCS 的部分请求形式。
- 同题干但题型、选项或答案有歧义时返回未命中，要求提供更多题目信息。
- 多选和多空答案采用 `#` 分隔。选择题返回选项文本，方便 OCS 根据当前顺序匹配。
