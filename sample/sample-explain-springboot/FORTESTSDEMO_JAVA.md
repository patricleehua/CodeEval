# fortestsdemo (Java) — code-eval 测试演示

该仓库内已新增一组 Java 示例代码，用于模拟代码检查工具在以下维度的检测能力：

- Correctness: 故意放入可触发失败测试的逻辑错误
- Quality: 故意放入未使用变量、可疑空比较等质量问题
- Security: 故意放入命令注入、SQL 注入、弱哈希、反序列化等风险写法
- Maintainability: 放入高复杂度分支函数

## 代码位置

- `src/main/java/com/patrick/simpleexplainspringboot/fortestsdemo/Calculator.java`
- `src/main/java/com/patrick/simpleexplainspringboot/fortestsdemo/StringUtils.java`
- `src/main/java/com/patrick/simpleexplainspringboot/fortestsdemo/InsecureExamples.java`
- `src/main/java/com/patrick/simpleexplainspringboot/fortestsdemo/ComplexLogic.java`

## 测试位置

- `src/test/java/com/patrick/simpleexplainspringboot/fortestsdemo/TestCalculator.java`（20 条，5 条故意失败）
- `src/test/java/com/patrick/simpleexplainspringboot/fortestsdemo/TestStringUtils.java`（12 条，4 条故意失败）
- `src/test/java/com/patrick/simpleexplainspringboot/fortestsdemo/TestComplexLogic.java`（20 条，全部通过）

总计 52 条测试，目标分布：43 通过，9 失败。
