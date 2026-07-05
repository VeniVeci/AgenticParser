# AgenticParser

AgenticParser 用于解析 Markdown、PDF、DOCX 文件，将内容转换为统一的中间表示，再应用可审计的清洗规则，最后导出干净的 Markdown 和 JSON 报告。

## 功能

- 使用统一 IR 表示文档、页面、块和文本片段。
- 基于规则清洗内容，并保留策略处理轨迹。
- 支持 Markdown、PDF、DOCX 输入。
- 为 PDF/DOCX 解析生成页面检查信息。
- 输出质量评分和问题报告。
- 支持单文件解析和目录批量解析。

## 安装

以可编辑模式安装：

```powershell
pip install -e .
```

如果需要解析 PDF，安装可选 PDF 依赖：

```powershell
pip install -e ".[pdf]"
```

如果不安装包，也可以直接设置源码路径运行：

```powershell
$env:PYTHONPATH="src"
```

## 基本用法

解析单个文档：

```powershell
python -m agentic_parser parse `
  path\to\input.md `
  --memory memory\rules `
  --out outputs\latest
```

PDF 或 DOCX 使用相同命令：

```powershell
python -m agentic_parser parse `
  path\to\input.pdf `
  --memory memory\rules `
  --out outputs\latest
```

批量解析目录：

```powershell
python -m agentic_parser parse-batch `
  path\to\documents `
  --memory memory\rules `
  --out outputs\batch
```

## 输出

每次解析会生成：

- `parsed.md`：清洗后的 Markdown。
- `parsed.ir.json`：完整中间表示。
- `report.json`：命中规则、问题列表、后端报告和质量评分。

批量解析还会生成：

- `batch_summary.json`：每个文件的状态和评分摘要。

## 规则

规则是 `memory/rules/` 下的 Markdown 文件，文件头使用 TOML。

示例：

```toml
id = "drop_strike_text_contract"
priority = 100
action = "drop_span"
reason = "删除废弃的修订文本。"

[scope]
doc_family = "contract"

[trigger]
style = "strike"
```

支持的动作：

- `drop_span`
- `drop_block`

常用触发字段：

- `block_type`
- `style`
- `text_contains`

常用作用域字段：

- `doc_family`
- `template_cluster`

## 命令行参数

常用参数：

- `--backend`：指定 `plain-markdown`、`pdf` 或 `docx`，默认自动选择。
- `--doc-family`：传入文档类型，用于匹配带作用域的规则。
- `--revision-agent`：可选 `none` 或 `heuristic`。
- `--memory`：规则目录。
- `--out`：输出目录。

## Python API

```python
from pathlib import Path

from agentic_parser.pipeline import run_parse_pipeline

result = run_parse_pipeline(
    input_path=Path("path/to/input.md"),
    memory_dir=Path("memory/rules"),
    doc_family="contract",
)

print(result.markdown)
print(result.report())
```

## 测试

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```
