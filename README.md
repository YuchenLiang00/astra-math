# Astra 精选习题集

Looogan × GPT 6.3 Astra

四门课可以从同一道题开始。给出三个点 $(0,0),(1,1),(2,4)$，怎样画一条直线才算“最贴近”它们？翻到四册的 X.01，分别用偏导、投影、垂距和回归模型回答。前三种算法中哪些最小化了同一个量，哪些改变了问题？

## 第一版 · v1.0.0

| 分册 | 练习与联读 | 两套模拟卷 | 总题数 | 阅读 | 编辑 |
|---|---:|---:|---:|---|---|
| 高等数学 | 60 | 20 | 80 | [PDF](books/calculus.pdf) | [Markdown](books/calculus.md) |
| 线性代数 | 36 | 20 | 56 | [PDF](books/linear.pdf) | [Markdown](books/linear.md) |
| 解析几何 | 36 | 20 | 56 | [PDF](books/geometry.pdf) | [Markdown](books/geometry.md) |
| 概率论与数理统计 | 36 | 20 | 56 | [PDF](books/statistics.pdf) | [Markdown](books/statistics.md) |

共 248 道题、8 套试卷、132 页。题目集中在前，解答集中在后。PDF 目录有独立的题目页码和解答页码，点击题号可以往返。

高数册依照同济大学数学科学学院《高等数学》第八版[上册](https://www.hep.com.cn/book/show/9bbb9470-3576-4736-8bf7-018b8b5fb298)和[下册](https://xuanshu.hep.com.cn/front/book/findBookDetail?bookId=62bc8b97938b7cc2960eebb7)的章节顺序。04、04A、04B 共十二题用来复习不定积分。建议先独立完成自己所用版本的总习题四，再用这三组题检验迁移能力。各册题目独立编写，非教材原题汇编，也不声称预测具体学校考题。

## 选择练习

| 难度 | 数量 | 训练目标 |
|---|---:|---|
| ★ | 49 | 定义与直接运算 |
| ★★ | 83 | 教材典型题型 |
| ★★★ | 70 | 方法选择和知识综合 |
| ★★★★ | 34 | 参数、边界与构造 |
| ★★★★★ | 12 | 拓展证明与最优性 |

星级是编辑估计，未按真实得分率校准。期末复习可先做一、二星和 A 卷，再根据错题回到对应专题。每册 A 卷 90 分钟、B 卷 120 分钟，每卷 100 分。A 卷不含四、五星题。B 卷最后一道为五星题。

## 四科联读

| 编号 | 同一背景 | 高等数学 | 线性代数 | 解析几何 | 概率统计 |
|---|---|---|---|---|---|
| X.01 | 三点拟合 | 驻点 | 正交投影 | 垂直距离 | 残差方差 |
| X.02 | 三角区域 | 二重积分 | 面积变换 | 平行截线 | 差的分布 |
| X.03 | 二次型 | 条件极值 | 正交对角化 | 椭圆主轴 | 正态平方和 |
| X.04 | 偏心圆盘 | 局部展开 | 仿射反射 | 切线与弦 | 边缘密度 |

X.02 的二重积分除以三角形面积就是概率册的二阶矩。X.03 的两个特征值同时决定单位圆上的极值、椭圆半轴和随机二次型的均值。

## 维护与构建

题库在 data 中。每行的首数字为星级，题干以中文句号或问号结尾，之后紧接竖线和解答。新专题用井号开头。每专题四题，试卷各十题。保持跨科题号稳定。修改后同步更新统计量与验证脚本中的规模断言。

构建需要 Python 3.11 或更新版本、Node.js 与 npm，系统字体使用 Noto Serif CJK SC、Noto Sans CJK SC 和 Liberation Serif。在仓库根目录执行以下命令。

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install --ignore-scripts
python -m playwright install chromium
python tools/build.py
python tools/verify.py
```

若已安装 Chromium，可用 CHROMIUM 环境变量指定可执行文件。KaTeX 本地渲染，无需在线公式服务。不同字体或浏览器可能改变折行，构建时检查版心溢出。验证脚本覆盖题号、星级、题干和解答同步、页数、书签及跳转，不验证全部数学推导。

公开候选稿使用 ASTRA 字样。若另有已获使用许可的标志文件，可运行以下命令生成单独的排版稿。请用可信的本地 SVG。

```sh
python tools/build.py --logo /path/to/mark.svg --out ../review
python tools/verify.py ../review
```

## 许可与勘误

请参阅 [个人学习许可](LICENSE)。保留法定权利及平台允许的使用。四册由 Looogan 策划并借助生成式 AI 编写，独立制作。发现错题请在 Issues 写明版本、科目、题号和可复现的推导。请不要上传无权公开的整页教材扫描件。
