# 来源与状态核对

核对日期：2026-12-04。

| 来源 | 本次确认的内容 |
|---|---|
| [OEIS A390148](https://oeis.org/A390148/internal) | 第 23 次修订，2025-11-17；作者 Charles L. Hohn；关于 $p\equiv2\pmod3$ 的相同正偶数赋值断言位于“观察前 1000 行、向无限范围推广仍为猜想”的段落中。 |
| [Left to Solve A390148](https://lefttosolve.com/p/oeis-a390148) | 用户指定网站确实收录该条目；页面已经接受的形式目标是另一个关于 $p\equiv1\pmod3$ 的断言。API 中 `solution` 非空，不能把整个条目说成全无解答。 |
| [trureturing 来源说明](https://the-omega-institute.github.io/trureturing-mdbook/Library/ArithUnits/hohn2025a390148.html) | 已有素数 3 及共享整除性证明；明确将偶赋值断言与这些结果区分。 |
| [trureturing 结果范围](https://www.trureturing.org/research/hohn-a390148-split-prime-shared-divisibility/) | 明确说明惰性素数的偶赋值条件不由所展示结果解决。 |
| [PR #61048](https://github.com/lefttosolve2/open-math-agents/pull/61048) | 本次实际读取公开 Lean 文件：包含 `primitive_sphere_radii_v3` 和 split-prime `result`；最终目标调用后者。已有结果的署名与代码来源保留在原提交中。 |

检索还包含 A390148 与 `inert`、`even valuation`、`2 mod 3` 等组合，以及网站关联公开仓库的相关提交记录。本次未发现所选偶赋值断言的完整证明。这里记录检索范围，不将“未检索到”提升为全球不存在已有证明的保证。

论文的主要定理只针对所选的全部 $p\equiv2\pmod3$ 素数及全部原始正整数四元组。没有用网站某一已接受的其他形式目标替换原始猜想，也没有把有限数值核验当作无限范围证明。

数值表是 Hohn 在 OEIS 公开的 [b390148.txt](https://oeis.org/A390148/b390148.txt)，复制到 `data/b390148.txt`。出处、哈希及条目文字许可说明见 [data/README.md](data/README.md)。
