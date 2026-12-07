# 订单 API 自动化测试

练习项目：使用 FastAPI 模拟订单服务，通过 pytest 和 TestClient 验证接口。每条测试使用独立的 SQLite 临时数据库。测试使用模拟商品和订单，不依赖真实业务服务或用户数据。

## 已验证结果

在 Linux、Python 3.12.16 环境运行：**10 条用例全部通过，应用代码行覆盖率 92%（99/108 行）**。这不是分支覆盖率，也不是 GitHub Actions 的运行结果。

用例涵盖健康检查、商品查询、下单扣减库存、非法数量、已支付订单禁止取消、取消订单后恢复库存。库存不足与订单详情查询尚未覆盖。

[下载并在浏览器中打开 pytest HTML 报告](reports/pytest-report.html)

## 本地运行

建议先创建并激活虚拟环境：

```bash
python -m pip install -r requirements.txt
python -m pytest -v
```

生成单文件 HTML 报告：

```bash
python -m pytest --html=pytest-report.html --self-contained-html --cov=app --cov-report=term-missing
```

Windows 也可以从项目根目录运行 `scripts/run.ps1`，生成测试报告与覆盖率明细。接口与用例说明见 [docs](docs/)。
