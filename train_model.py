import os
import io
import numpy as np
import pandas as pd
import boto3
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

# читаем параметры из переменных окружения
S3_ENDPOINT = os.environ["S3_ENDPOINT"]
S3_ACCESS_KEY = os.environ["S3_ACCESS_KEY"]
S3_SECRET_KEY = os.environ["S3_SECRET_KEY"]
S3_BUCKET = os.environ["S3_BUCKET"]
S3_FILE_KEY = os.environ["S3_FILE_KEY"]
S3_REGION = os.environ.get("S3_REGION", "ru-central1")

# подключились S3
s3 = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT,
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY,
    region_name=S3_REGION,
)

# чтение
response = s3.get_object(Bucket=S3_BUCKET, Key=S3_FILE_KEY)
df_s3 = pd.read_csv(io.BytesIO(response["Body"].read()))

# 0 зделали nan
for col in ['bathrooms', 'bedrooms', 'beds']:
    df_s3.loc[df_s3[col] == 0, col] = np.nan
    
# обработали minimum_nights     
df_s3 = df_s3[df_s3['minimum_nights'] < 30].copy()

# Смотрим price - наличие тяжелого хвоста, предлагается обрезать значения по 99 перцентиля
quant_99 = df_s3['price'].quantile(0.99)
df_s3 = df_s3[df_s3['price'] <= quant_99].copy()

# сформировали таргет и признаки
y = np.log1p(df_s3['price'])
X = df_s3.drop(columns=['listing_id', 'snapshot_date', 'price'])

# разбиение
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
chisl_priznaki = ['latitude', 'longitude', 'accommodates', 'bathrooms', 'bedrooms', 'beds', 'minimum_nights']
cat_priznaki = ['neighbourhood_cleansed', 'property_type', 'room_type']

# препроцессинг и пайплайн
cat_transformer = Pipeline(steps=[
    ('onehot', OneHotEncoder(handle_unknown='ignore')),
])
chisl_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='median')),
])
preprocessor = ColumnTransformer(transformers=[
    ('chisl', chisl_transformer, chisl_priznaki),
    ('cat', cat_transformer, cat_priznaki),
])
pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('random_forest', RandomForestRegressor(
        n_estimators=300,
        n_jobs=-1,
        random_state=42,
    )),
])

# обучение
pipeline.fit(X_train, y_train)

# оценка
y_pred = pipeline.predict(X_test)
y_test_price = np.expm1(y_test)
y_pred_price = np.expm1(y_pred)
print(f'MAE: {mean_absolute_error(y_test_price, y_pred_price):.2f}')
print(f'RMSE: {np.sqrt(mean_squared_error(y_test_price, y_pred_price)):.2f}')
print(f'R2: {r2_score(y_test, y_pred):.4f}')

# сохранение
os.makedirs("/models", exist_ok=True)
joblib.dump(pipeline, '/models/model.pkl')
