"""Build report and current documentation using regenerated results, not hard-coded metrics."""
import json
from pathlib import Path
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from xml.sax.saxutils import escape

def generate(root):
    root=Path(root); r=root/'reports'; m=json.loads((root/'models/model_metadata.json').read_text()); results=pd.read_csv(r/'ml_results/model_comparison.csv'); eda=(r/'eda_results/key_findings.txt').read_text(); ml=(r/'ml_results/key_findings.txt').read_text(); bias=pd.read_csv(r/'eda_results/selection_bias.csv'); sensitivity=pd.read_csv(root/'data/processed/threshold_sensitivity.csv')
    table='| Model | MAE (USD) | RMSE (USD) | R² |\n|---|---:|---:|---:|\n'+'\n'.join(f'| {x.Model} | {x.MAE:,.2f} | {x.RMSE:,.2f} | {x.R2:.4f} |' for x in results.itertuples())
    readme=root/'README.md'; text=readme.read_text().split('<!-- CURRENT RESULTS -->')[0]; readme.write_text(text+'\n<!-- CURRENT RESULTS -->\n## Current results\n\n'+table+'\n\nSelected by training CV: '+m['selected_model']+'\n\n```text\n'+eda+'\n'+ml+'\n```\n',encoding='utf-8')
    log=root/'AI_LOG.md'; text=log.read_text().split('<!-- CURRENT RESULTS -->')[0]; log.write_text(text+'\n<!-- CURRENT RESULTS -->\n## Rebuilt model results\n\n'+table+'\n',encoding='utf-8')
    styles=getSampleStyleSheet(); story=[]
    def para(s,style='BodyText'): story.append(Paragraph(escape(str(s)),styles[style]));story.append(Spacer(1,7))
    def heading(s):para(s,'Heading1')
    def figure(name):
        f=r/name
        if f.exists():
            im=Image(str(f)); im._restrictSize(460,330);story.append(im);para(f.stem.replace('_',' '),'Caption' if 'Caption' in styles else 'BodyText')
    para('TMDB Movie Analytics and Revenue Prediction','Title');para('Introduction to Data Mining and Storage | Individual final project');para('Author: ____________________');heading('Abstract');para(f"This project integrates historical TMDB movie data, relational storage, exploratory analysis and revenue regression. The revised dataset contains {m['total_records']} eligible financial records. The model selected by training cross-validation is {m['selected_model']}. Held-out MAE is USD {m['test_metrics']['MAE']:,.0f}; R² is {m['test_metrics']['R2']:.3f}. Estimates are exploratory, not guaranteed forecasts.")
    heading('1. Data and methodology');para('Source: https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata. Movie and credits files are joined by movie ID. Duplicate IDs and foreign keys are checked. Nonpositive runtime and financial values below USD 1,000 are treated as missing. The latter is a heuristic, not proof of incorrect data. Original files remain unchanged.');para(sensitivity.to_string(index=False));para('Financial completeness is selective:');para(bias.to_string(index=False));heading('2. Database and storage');para('DuckDB provides embedded analytical SQL without a separate server. Three tables represent movies, genres and their many-to-many relationship. Cast and director lists and derived financial values are deliberately denormalized for the assignment scope.');figure('schema.png');heading('3. Exploratory analysis');
    for line in eda.splitlines():
        if line.strip():para(line)
    for f in ['09_budget_vs_revenue.png','15_average_revenue_by_genre.png','17_median_roi_by_genre.png','25_pearson_correlation_matrix.png']:figure('figures/'+f)
    heading('4. Machine learning');para('The 80/20 random split uses seed 42. Five-fold cross-validation and tuning use training data only. Preprocessing is inside pipelines. Post-release ratings, votes, popularity and target-derived profit and ROI are excluded. Linear regression drops redundant genre count and constant training columns. A budget-only model measures incremental predictive value.');
    data=[['Model','MAE ($M)','RMSE ($M)','R²']]+[[x.Model,f'{x.MAE/1e6:.2f}',f'{x.RMSE/1e6:.2f}',f'{x.R2:.4f}'] for x in results.itertuples()]; t=Table(data,colWidths=[190,85,85,65]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#24364b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTSIZE',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef2f5')]) ]));story.append(t)
    for line in ml.splitlines():
        if line.strip():para(line)
    for f in ['34_model_comparison_rmse.png','37_actual_vs_predicted_revenue.png','40_overfitting_analysis.png','43_permutation_feature_importance.png']:figure('figures/'+f)
    heading('5. Application and conclusion');para('Streamlit provides overview, movie explorer, genre analysis, financial analysis, revenue prediction and model evaluation. Predictions are restricted to observed budget and year ranges and display held-out MAE. Financial returns are proxies, not actual profits. Historical nominal dollars, selection bias, overlapping genres and random splitting limit generalization.');heading('6. AI use and references');para('ChatGPT assisted implementation; Claude audited the original repository. AI_LOG.md records actual issues and corrections. References: TMDB 5000 Movie Dataset (Kaggle); DuckDB documentation; scikit-learn documentation; pandas documentation; Streamlit documentation; Breiman (2001), Random Forests, Machine Learning 45, 5–32.');SimpleDocTemplate(str(r/'final_report.pdf'),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=48).build(story)
if __name__=='__main__':generate(Path(__file__).resolve().parent)
