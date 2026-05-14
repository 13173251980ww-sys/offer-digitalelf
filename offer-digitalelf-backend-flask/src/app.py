from flask import Flask
from utils.config import GLOBAL_CONFIG
app = Flask(__name__)

@app.route('/')
def test_yaml():  # put application's code here
    return GLOBAL_CONFIG.get("llm",{}).get("base_url",{})

if __name__ == '__main__':
    app.run()


