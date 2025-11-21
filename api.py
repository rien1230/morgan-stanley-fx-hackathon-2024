import json 

import requests 

import numpy as np 

import time 

  

# Constants 

URL = "http://fx-trading-game.westeurope.azurecontainer.io:443" 

TRADER_ID = "your_trader_id_here" 

SIDE = {"BUY": "buy", "SELL": "sell"} 

MA_SHORT_PERIOD = 20 

MA_LONG_PERIOD = 50 

RSI_PERIOD = 14 

  

# Functions to interact with the API 

def get_price(): 

    api_url = f"{URL}/price/EURGBP" 

    res = requests.get(api_url) 

    if res.status_code == 200: 

        return json.loads(res.content.decode('utf-8'))["price"] 

    return None 

  

def trade(trader_id, qty, side): 

    api_url = f"{URL}/trade/EURGBP" 

    data = {"trader_id": trader_id, "quantity": qty, "side": side} 

    res = requests.post(api_url, json=data) 

    if res.status_code == 200: 

        resp_json = json.loads(res.content.decode('utf-8')) 

        if resp_json["success"]: 

            return resp_json["price"] 

    return None 

  

# Moving Average Calculation 

def moving_average(data, period): 

    return np.convolve(data, np.ones(period), 'valid') / period 

  

# RSI Calculation 

def rsi(data, period=RSI_PERIOD): 

    deltas = np.diff(data) 

    seed = deltas[:period] 

    up = seed[seed >= 0].sum() / period 

    down = -seed[seed < 0].sum() / period 

    rs = up / down 

    rsi = np.zeros_like(data) 

    rsi[:period] = 100. - 100. / (1. + rs) 

  

    for i in range(period, len(data)): 

        delta = deltas[i - 1] 

        if delta > 0: 

            upval = delta 

            downval = 0. 

        else: 

            upval = 0. 

            downval = -delta 

        up = (up * (period - 1) + upval) / period 

        down = (down * (period - 1) + downval) / period 

        rs = up / down 

        rsi[i] = 100. - 100. / (1. + rs) 

    return rsi 

  

# Main trading loop 

def trading_bot(): 

    price_history = [] 

  

    while True: 

        price = get_price() 

        if price is not None: 

            price_history.append(price) 

  

            if len(price_history) >= MA_LONG_PERIOD: 

                short_ma = moving_average(price_history, MA_SHORT_PERIOD)[-1] 

                long_ma = moving_average(price_history, MA_LONG_PERIOD)[-1] 

                rsi_values = rsi(price_history) 

  

                # Detect buy/sell signals 

                if short_ma > long_ma and rsi_values[-1] < 30: 

                    print("Buy signal") 

                    trade(TRADER_ID, 100, SIDE["BUY"])  # Example quantity 

                elif short_ma < long_ma and rsi_values[-1] > 70: 

                    print("Sell signal") 

                    trade(TRADER_ID, 100, SIDE["SELL"])  # Example quantity 

  

        time.sleep(10)  # Adjust the sleep time as needed 

  

if _name_ == '_main_': 

    trading_bot() 