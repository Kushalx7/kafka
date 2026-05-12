import joblib
import pandas as pd

model = joblib.load("app/ml/stock_model.pkl")

def predict_price(open_price, high, low, volume):
    input_df = pd.DataFrame([{
        "open": open_price,
        "high": high,
        "low": low,
        "volume": volume
    }])
    return model.predict(input_df)[0]

if __name__ == "__main__":
    prediction = predict_price(100, 105, 98, 1000000)
    print(f"Predicted close price: {prediction}")
