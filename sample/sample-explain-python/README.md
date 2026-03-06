# fortestsdemo — code-eval 测试演示项目

这是一个专门用来测试 `code-eval` 评估管道的模拟项目。项目中故意包含了各种代码质量问题，以验证评估管道的各项检测能力。

## 项目结构

```
fortestsdemo/
├── pyproject.toml              # 项目配置
├── README.md                   # 本文件
├── evaluation.json             # code-eval 输出的评估报告
├── fortestsdemo/               # 源代码包
│   ├── __init__.py
│   ├── calculator.py           # 含 bugs + lint 问题
│   ├── string_utils.py         # 含 bugs 的字符串工具
│   ├── insecure.py             # 安全漏洞示例
│   └── complex_logic.py        # 高复杂度代码
└── tests/                      # 测试套件
    ├── __init__.py
    ├── test_calculator.py      # 含通过和失败的测试
    ├── test_string_utils.py    # 含通过和失败的测试
    └── test_complex_logic.py   # 全部通过的测试
```

## 覆盖的评估维度

### 1. Correctness（正确性）— pytest
- **43/52 测试通过** (83%)
- 故意的 Bug：
  - `buggy_average()`: 分母 off-by-one 错误 (+1)
  - `incorrect_factorial()`: 基础情况错误 (0! = 0 而非 1)
  - `divide()`: 缺少零除检查
  - `count_vowels()`: 遗漏字母 'u'
  - `truncate()`: 边界情况未处理 (max_length < 3)
  - `buggy_join()`: 未将非字符串类型转为字符串

### 2. Quality（质量）— ruff
- **5 个 lint 问题**
- F841: 变量赋值但未使用 (`result`, `another`)
- F401: 导入但未使用 (`tempfile`, `pytest`)
- E711: 与 None 的比较使用 == 而非 is

### 3. Security（安全）— bandit
- **33 个安全问题** (3 critical, 7 high, 23 medium)
- B602: shell=True 的 subprocess 调用
- B605: os.system() 命令注入
- B102: exec() 使用
- B307: eval() 使用
- B301: pickle 反序列化
- B324: 弱 MD5 哈希
- B608: SQL 注入
- B506: 不安全的 YAML 加载
- B104: 绑定所有网络接口 (0.0.0.0)
- B105: 硬编码密码
- B108: 不安全的临时文件
- B101: assert 在测试中使用（误报）

### 4. Maintainability（可维护性）— radon
- **平均复杂度: 3.1**
- `deeply_nested_processor()`: CC = 57 (极高)
- `state_machine()`: CC = 20 (高)
- `another_complex_function()`: CC = 18 (高)

## 使用方法

```bash
# 从项目根目录运行 code-eval
uv run code-eval --targets fortestsdemo

# 输出到文件
uv run code-eval --targets fortestsdemo --output fortestsdemo/evaluation.json

# 生成 markdown 报告
uv run code-eval --targets fortestsdemo --output fortestsdemo/evaluation.json --summary fortestsdemo/summary.md
```

## 预期评估结果

| 维度 | 分数 | 说明 |
|------|------|------|
| Correctness | 0.83 | 43/52 测试通过 |
| Quality | 0.90 | 5 个 lint 问题 |
| Security | 0.00 | 33 个安全问题（扣分超过上限） |
| Maintainability | 1.00 | 平均 CC=3.1（低于阈值 5） |
| **Overall** | **0.71** | 加权综合得分 |
