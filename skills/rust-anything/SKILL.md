---
name: rust-anything
description: 校验 Rust 移植（port）是否与原程序行为一致的本地工具技能。agent 写了 Rust 代码时，用它记录原程序行为→对移植版重放相同输入→指出差异在哪。触发词：Rust port、移植校验、rust-anything、行为一致性。本地运行，无账号无遥测。
---

# Rust Anything（Rust 移植校验）

上游：https://github.com/erkamyaman/rust-anything（MIT；crates.io 与 npm 双发布，见 rustanything.ai）。本技能是其使用方法的蒸馏载体；做 Rust 移植/重写时按此执行。

## 它是谁
你（agent）写了 Rust，但怎么知道它和你替换的那个程序行为一致？Rust Anything 记录原程序**怎么表现**，对移植版**重放相同输入**，把两者**差异标出来**。全本地运行：无账号、无遥测。

## 何时用
- 把 Python/Node/C/Ruby/C++/Java 等程序**移植成 Rust**，或 Rust 里替换/重写某模块。
- 移植后验收：新代码与原程序逐输入行为一致性核对。

## 怎么用（蒸馏）
1. **记录行为基线**：对原程序采样记录输入→输出行为。
2. **重放对照**：对 Rust 移植版喂同样的输入。
3. **看差异**：工具指出两者不一致的具体位置。
4. 有差异 → 定位是移植逻辑错、边界错还是语义漂移，修到一致为止。

## 安装
- npm：`npm install -g rust-anything`
- cargo：`cargo install rust-anything`
- 验证：跑一次 demo（仓库 `demo/fixtures/*` 有跨语言对照样例）。

## 边界
- 只验**行为一致性**，不评代码质量/性能（性能另走 profiling）。
- 复杂系统调用（网络/时间/并发）的确定性重放有天然局限，差异报告需结合上下文判读。
