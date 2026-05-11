#!/usr/bin/env python3
"""Build a thesis draft markdown from repository evidence + metadata."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def lang_summary(language_distribution: dict[str, int]) -> str:
    if not language_distribution:
        return "未检测到明确语言分布，请补充仓库信息。"
    chunks = [f"{k}（{v} 文件）" for k, v in language_distribution.items()]
    return "，".join(chunks)


def render_markdown(evidence: dict, meta: dict) -> str:
    title_cn = meta.get("title_cn", "（请填写中文题目）")
    title_en = meta.get("title_en", "（Please Fill English Title）")
    major = meta.get("major", "计算机科学与技术")
    student = meta.get("student_name", "（请填写姓名）")
    advisor = meta.get("advisor_name", "（请填写指导教师）")

    repo_name = evidence.get("project_name", "unknown-repo")
    source_files = evidence.get("source_files", 0)
    total_files = evidence.get("total_files", 0)
    frameworks = "、".join(evidence.get("framework_signals", [])) or "未明显检测到框架"
    key_dirs = "、".join(evidence.get("key_directories", [])[:10]) or "（请补充）"
    langs = lang_summary(evidence.get("language_distribution", {}))
    readme_excerpt = (evidence.get("readme_excerpt") or "（README 为空）").strip()

    return f"""# {title_cn}

## 中文摘要
本文围绕仓库 `{repo_name}` 开展设计与实现工作，研究对象属于 {major} 领域的软件工程实践。系统开发中共识别 {total_files} 个文件，其中源代码文件 {source_files} 个。技术栈以 {langs} 为主，框架信号包括：{frameworks}。本文重点从需求分析、系统设计、关键模块实现、实验与结果分析四个层面展开论述。

关键词：{major}；软件工程；代码仓库分析；系统实现

## Abstract
This thesis presents the design and implementation process based on the repository `{repo_name}`. The project includes {source_files} source files out of {total_files} files in total. The primary language distribution is {langs}. Detected framework signals include {frameworks}. The work discusses requirement analysis, architecture design, key module implementation, and experiment-driven evaluation.

Keywords: software engineering; code repository; system implementation

## 1 绪论
### 1.1 研究背景与意义
结合毕业设计任务，阐述本课题在工程实践中的价值，以及在可维护性、可扩展性、开发效率等方面的意义。

### 1.2 国内外研究现状
请结合文献补充本节，建议覆盖 8-15 篇近年文献并给出对比分析。

### 1.3 研究内容与论文结构
本文以 `{repo_name}` 为研究对象，围绕以下内容展开：
1. 基于仓库现状完成需求分析与问题定义；
2. 设计系统架构与模块边界；
3. 实现关键功能并验证可行性；
4. 通过实验对结果进行量化评估。

## 2 需求分析
### 2.1 项目概况
仓库名称：`{repo_name}`
主要目录：{key_dirs}
主要技术：{langs}
识别框架：{frameworks}

### 2.2 功能需求
请结合代码与项目文档补充功能需求列表（建议按“用户可见功能/后台支撑功能”分类）。

### 2.3 非功能需求
建议覆盖性能、可靠性、可维护性、安全性、可测试性等维度。

## 3 系统设计
### 3.1 总体架构设计
根据仓库结构抽象系统分层、模块职责与依赖关系，并补充架构图。

### 3.2 数据与接口设计
基于代码中的实体、接口或数据库模型，补充核心数据结构与接口约束。

### 3.3 关键流程设计
围绕核心业务路径绘制流程图，描述输入、处理、输出与异常路径。

## 4 系统实现
### 4.1 开发环境
请补充操作系统、开发工具、依赖版本、运行命令。

### 4.2 关键模块实现
对照代码仓库，拆解 2-4 个关键模块，写清楚职责、核心算法和实现细节。

### 4.3 关键代码说明
建议粘贴必要代码片段，并结合注释说明设计取舍。

## 5 系统测试与结果分析
### 5.1 测试方案
补充测试环境、测试数据、评价指标。

### 5.2 测试结果
补充表格与图表，给出对比实验结果和误差分析。

### 5.3 结果讨论
分析系统优势、局限和改进方向。

## 6 总结与展望
总结本文工作完成情况、创新点与不足，并提出后续优化方向。

## 参考文献
[1] （请按学校规范填写文献条目）

## 致谢
感谢指导教师 {advisor}、团队成员及家人的支持。

---

## 附：仓库证据节选
### README 节选
{readme_excerpt}

### 作者信息
- 学生姓名：{student}
- 专业：{major}
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", required=True, help="Repository evidence JSON")
    parser.add_argument("--meta", required=True, help="Thesis metadata JSON")
    parser.add_argument("--output", required=True, help="Output markdown path")
    args = parser.parse_args()

    evidence = load_json(Path(args.evidence))
    meta = load_json(Path(args.meta))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_markdown(evidence, meta), encoding="utf-8")
    print(f"[OK] Wrote thesis markdown: {output}")


if __name__ == "__main__":
    main()
