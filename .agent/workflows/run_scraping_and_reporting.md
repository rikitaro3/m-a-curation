---
description: スクレイピングとレポート作成スクリプトの実行
---

このワークフローは、フリーランスプラットフォーム、サイト売買(M&A)サイト、Amazonの監視用スクリプトの実行とレポート作成を自動化します。

1. 依存関係のインストール
   ```bash
   pip install -r requirements.txt
   ```

2. **フリーランス案件の分析**
   CrowdWorksとLancersからデータを収集するスクリプトを実行します。
   ```bash
   python src/freelance_scraper.py
   ```
   
   生成されたMarkdown形式のレポートを分析します。
   ```bash
   python src/analyze_freelance_report.py
   ```
   
   CSVデータを分析して詳細なニーズを抽出します。
   ```bash
   python src/analyze_detailed_needs.py
   ```

3. **サイト売買(M&A)の分析**
   ラッコM&Aからサイト売買データを収集します。
   ```bash
   python src/rakkoma_scraper.py
   ```
   
   収集したデータのトレンドを分析します。
   ```bash
   python src/analyze_trends.py
   ```

4. **Amazonの監視**
   Amazonの監視スクリプトを実行します。
   ```bash
   python src/amazon_monitor.py
   ```
