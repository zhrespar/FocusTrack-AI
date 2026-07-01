# FocusTrack AI — Behavioral Productivity Analysis System

## Project Overview

FocusTrack AI, kullanıcıların bilgisayar kullanım davranışlarını analiz ederek üretkenlik durumunu tahmin etmeyi amaçlayan bir makine öğrenmesi projesidir. Projede kullanıcı davranışlarından elde edilen typing, mouse, scroll, idle time, application usage, focus duration ve context switching gibi özellikler kullanılmıştır.

Bu çalışma kapsamında hem classification hem de regression problemleri ele alınmıştır:

* Classification: Kullanıcının üretkenlik sınıfını tahmin etmek
* Regression: Kullanıcının productivity score değerini tahmin etmek

Dataset, proje kapsamında kendi oluşturulan/simüle edilen kullanıcı davranış verilerinden hazırlanmıştır. Bu yönüyle proje, kendi veri setini oluşturma aşamasını da içermektedir.

## Dataset Information

Dataset, kullanıcıların farklı çalışma oturumları boyunca ürettiği davranışsal kayıtları içermektedir.

Temel veri seti özellikleri:

* Dataset Name: FocusTrack AI Behavioral Productivity Dataset
* Data Type: Behavioral productivity dataset
* Number of Records: 43,200+
* Number of Features: 50+
* Number of Users: 15
* Session Duration: 30 minutes
* Collection Period: 08 April 2026 – 25 April 2026
* Project Development Period: 25 April 2026 – 31 May 2026

## Main Pipeline

Projede aşağıdaki aşamalar uygulanmıştır:

1. Data Collection
2. Raw Dataset Generation
3. Data Cleaning and Preprocessing
4. Missing Value Analysis
5. Feature Type Analysis
6. Label Encoding
7. One-Hot Encoding
8. Feature Engineering
9. Correlation and Distribution Analysis
10. Standardization / Normalization
11. Session-Based Robust Train-Test Splitting
12. SMOTE Data Balancing
13. Machine Learning Model Training
14. Deep Learning Model Training
15. Hyperparameter Tuning
16. Model Evaluation
17. ROC-AUC Analysis
18. Confusion Matrix Analysis
19. Regression Modeling
20. Feature Selection / Reduction
21. Runtime Analysis
22. Final Model Selection
23. Model Saving and Reload Testing
24. GUI Integration Preparation

## Machine Learning Models

Aşağıdaki Machine Learning modelleri uygulanmıştır:

* Logistic Regression
* Support Vector Machine
* Random Forest
* Decision Tree
* K-Nearest Neighbors
* Gradient Boosting Classifier
* Voting Classifier

Model performansları Accuracy, Precision, Recall ve Weighted F1-Score metrikleriyle karşılaştırılmıştır.

## Deep Learning Models

Aşağıdaki Deep Learning modelleri uygulanmıştır:

* Basic ANN
* Improved ANN
* 1D-CNN

Deep Learning modelleri, robust session-based split yapısı üzerinde değerlendirilmiştir.

## Regression Models

Productivity score tahmini için aşağıdaki regression modelleri denenmiştir:

* Linear Regression
* Random Forest Regressor
* Gradient Boosting Regressor
* ANN Regressor

Regression performansı MAE, MSE, RMSE ve R2 Score metrikleriyle değerlendirilmiştir.

## Robust Evaluation Strategy

İlk aşamalarda standart random train-test split ile çok yüksek sonuçlar elde edilmiştir. Ancak aynı session’a ait kayıtların hem eğitim hem test verisine düşebileceği fark edilmiştir. Bu durum model performansını olduğundan yüksek gösterebileceği için pipeline yeniden yapılandırılmıştır.

Bu nedenle:

* Session-based splitting uygulanmıştır.
* Train ve test session’ları ayrılmıştır.
* Data leakage riski azaltılmıştır.
* SMOTE yalnızca eğitim verisine uygulanmıştır.
* Weighted F1-Score final model seçiminde temel metrik olarak kullanılmıştır.

Bu yaklaşım, modelin gerçek dünya performansını daha güvenilir şekilde değerlendirmeyi sağlamıştır.

## Final Model

Robust evaluation ve hyperparameter tuning sonucunda en dengeli performansı Tuned Logistic Regression modeli göstermiştir.

Final model seçiminde yalnızca accuracy değil, özellikle Weighted F1-Score dikkate alınmıştır. Bunun nedeni veri setindeki sınıf dağılımının tamamen dengeli olmaması ve modelin tüm sınıflarda dengeli performans göstermesinin önemli olmasıdır.

Final model:

* Tuned Logistic Regression
* Fast inference time
* Stable generalization performance
* GUI/demo için uygun yapı

## Saved Outputs

Proje kapsamında aşağıdaki çıktılar oluşturulmuştur:

* Final trained model
* Scaler file
* Feature column list
* Confusion matrix figures
* ROC-AUC curve
* Model comparison tables
* Runtime analysis table
* Feature reduction comparison table
* Workflow diagram

## Project Workflow

Proje workflow diyagramı, veri toplama aşamasından final model deployment hazırlığına kadar tüm süreci göstermektedir. Diyagram, notebook içinde ve raporun Methodology / Project Workflow bölümünde kullanılmak üzere hazırlanmıştır.

## How to Run

1. Gerekli kütüphaneleri yükleyin.
2. Jupyter Notebook veya VS Code üzerinden notebook dosyasını açın.
3. Hücreleri sırayla çalıştırın.
4. Model training, evaluation, visualization ve saving adımları notebook içerisinde otomatik ilerlemektedir.
5. Final model, scaler ve feature columns dosyaları models klasöründe saklanmaktadır.

## Technologies Used

* Python
* Pandas
* NumPy
* Scikit-learn
* TensorFlow / Keras
* Matplotlib
* Seaborn
* Imbalanced-learn
* Joblib
* Jupyter Notebook

## Conclusion

Bu projede kullanıcı davranışlarından üretkenlik tahmini yapmak için kapsamlı bir Machine Learning pipeline geliştirilmiştir. Proje yalnızca model eğitimiyle sınırlı kalmamış; veri ön işleme, robust evaluation, hyperparameter tuning, deep learning comparison, regression analysis, feature reduction, runtime analysis ve deployment hazırlığı gibi birçok aşamayı içermiştir.

Final olarak Tuned Logistic Regression modeli, robust evaluation koşullarında en dengeli sonucu verdiği için final classification modeli olarak seçilmiştir.
