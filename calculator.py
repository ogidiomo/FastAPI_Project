from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
import math

app = FastAPI(title="Modern Calculator API")

# Pydantic models
class CalculationRequest(BaseModel):
    expression: str

class CalculationResponse(BaseModel):
    result: float
    expression: str
    error: Optional[str] = None

# Calculator functions
def safe_eval(expression: str) -> tuple[float, Optional[str]]:
    """Safely evaluate mathematical expressions"""
    try:
        # Replace common mathematical functions
        safe_dict = {
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'sqrt': math.sqrt,
            'log': math.log10,
            'ln': math.log,
            'pi': math.pi,
            'e': math.e,
            'abs': abs,
            'floor': math.floor,
            'ceil': math.ceil,
        }
        
        # Evaluate the expression
        result = eval(expression, {"__builtins__": {}}, safe_dict)
        return float(result), None
    except ZeroDivisionError:
        return None, "Division by zero is not allowed"
    except ValueError as e:
        return None, f"Mathematical error: {str(e)}"
    except Exception as e:
        return None, f"Invalid expression: {str(e)}"

# API endpoints
@app.post("/api/calculate", response_model=CalculationResponse)
async def calculate(request: CalculationRequest):
    """Calculate the result of a mathematical expression"""
    result, error = safe_eval(request.expression)
    
    if error:
        return CalculationResponse(
            result=None,
            expression=request.expression,
            error=error
        )
    
    return CalculationResponse(
        result=result,
        expression=request.expression
    )

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}

# Serve the frontend
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Modern Calculator</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }
            
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                padding: 30px;
                max-width: 400px;
                width: 100%;
                animation: slideIn 0.5s ease-out;
            }
            
            @keyframes slideIn {
                from {
                    opacity: 0;
                    transform: translateY(20px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
            
            h1 {
                text-align: center;
                color: #333;
                margin-bottom: 30px;
                font-size: 28px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            
            .display {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 15px;
                padding: 20px;
                margin-bottom: 20px;
                text-align: right;
            }
            
            .display-input {
                color: rgba(255, 255, 255, 0.7);
                font-size: 14px;
                margin-bottom: 8px;
                min-height: 20px;
                word-wrap: break-word;
            }
            
            .display-result {
                color: white;
                font-size: 32px;
                font-weight: 600;
                word-wrap: break-word;
                min-height: 40px;
            }
            
            .display-error {
                color: #ff6b6b;
                font-size: 14px;
                margin-top: 10px;
            }
            
            .buttons-grid {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 12px;
                margin-bottom: 15px;
            }
            
            button {
                padding: 15px;
                font-size: 18px;
                font-weight: 600;
                border: none;
                border-radius: 12px;
                cursor: pointer;
                transition: all 0.3s ease;
                color: #333;
                background-color: #f0f0f0;
            }
            
            button:hover {
                background-color: #e0e0e0;
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            }
            
            button:active {
                transform: translateY(0);
            }
            
            .operator {
                background-color: #667eea;
                color: white;
            }
            
            .operator:hover {
                background-color: #5568d3;
            }
            
            .equals {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                grid-column: span 2;
                font-size: 20px;
            }
            
            .equals:hover {
                box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
            }
            
            .clear {
                background-color: #ff6b6b;
                color: white;
                grid-column: span 2;
            }
            
            .clear:hover {
                background-color: #ff5252;
            }
            
            .backspace {
                background-color: #ffa502;
                color: white;
            }
            
            .backspace:hover {
                background-color: #ff8c00;
            }
            
            .functions-grid {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 12px;
            }
            
            .function-btn {
                background-color: #764ba2;
                color: white;
                font-size: 14px;
                padding: 12px;
            }
            
            .function-btn:hover {
                background-color: #6b3d95;
            }
            
            .info {
                text-align: center;
                color: #999;
                font-size: 12px;
                margin-top: 20px;
                padding-top: 20px;
                border-top: 1px solid #eee;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧮 Calculator</h1>
            
            <div class="display">
                <div class="display-input" id="expression">0</div>
                <div class="display-result" id="result">0</div>
                <div class="display-error" id="error"></div>
            </div>
            
            <div class="buttons-grid">
                <button class="clear" onclick="clearDisplay()">AC</button>
                <button class="backspace" onclick="backspace()">⌫</button>
                <button class="operator" onclick="appendOperator('/')">÷</button>
                <button class="operator" onclick="appendOperator('*')">×</button>
                
                <button onclick="appendNumber('7')">7</button>
                <button onclick="appendNumber('8')">8</button>
                <button onclick="appendNumber('9')">9</button>
                <button class="operator" onclick="appendOperator('-')">−</button>
                
                <button onclick="appendNumber('4')">4</button>
                <button onclick="appendNumber('5')">5</button>
                <button onclick="appendNumber('6')">6</button>
                <button class="operator" onclick="appendOperator('+')">+</button>
                
                <button onclick="appendNumber('1')">1</button>
                <button onclick="appendNumber('2')">2</button>
                <button onclick="appendNumber('3')">3</button>
                <button class="operator" onclick="appendOperator('.')">.</button>
                
                <button onclick="appendNumber('0')" style="grid-column: span 2;">0</button>
                <button class="operator" onclick="appendOperator('(')">(</button>
                <button class="operator" onclick="appendOperator(')')">)</button>
            </div>
            
            <div class="buttons-grid">
                <button class="function-btn" onclick="appendFunction('sqrt')">√</button>
                <button class="function-btn" onclick="appendFunction('abs')">|x|</button>
                <button class="function-btn" onclick="appendFunction('sin')">sin</button>
                <button class="function-btn" onclick="appendFunction('cos')">cos</button>
                <button class="function-btn" onclick="appendFunction('tan')">tan</button>
                <button class="function-btn" onclick="appendFunction('log')">log</button>
            </div>
            
            <button class="equals" style="width: 100%; margin-top: 12px; grid-column: auto;" onclick="calculate()">=</button>
            
            <div class="info">
                Modern Calculator built with FastAPI • Supports advanced functions
            </div>
        </div>
        
        <script>
            let expression = '';
            
            function appendNumber(num) {
                expression += num;
                updateDisplay();
            }
            
            function appendOperator(op) {
                if (expression === '') return;
                expression += op;
                updateDisplay();
            }
            
            function appendFunction(func) {
                expression += func + '(';
                updateDisplay();
            }
            
            function clearDisplay() {
                expression = '';
                document.getElementById('result').textContent = '0';
                document.getElementById('expression').textContent = '0';
                document.getElementById('error').textContent = '';
                updateDisplay();
            }
            
            function backspace() {
                expression = expression.slice(0, -1);
                updateDisplay();
            }
            
            function updateDisplay() {
                document.getElementById('expression').textContent = expression || '0';
            }
            
            async function calculate() {
                if (expression === '') return;
                
                try {
                    const response = await fetch('/api/calculate', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ expression: expression })
                    });
                    
                    const data = await response.json();
                    
                    if (data.error) {
                        document.getElementById('error').textContent = data.error;
                        document.getElementById('result').textContent = 'Error';
                    } else {
                        document.getElementById('error').textContent = '';
                        // Format result with appropriate decimal places
                        const result = Math.round(data.result * 1e10) / 1e10;
                        document.getElementById('result').textContent = result;
                        expression = result.toString();
                        document.getElementById('expression').textContent = expression;
                    }
                } catch (error) {
                    document.getElementById('error').textContent = 'Connection error';
                }
            }
            
            // Allow Enter key to calculate
            document.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    calculate();
                } else if (e.key >= '0' && e.key <= '9') {
                    appendNumber(e.key);
                } else if (['+', '-', '*', '/', '(', ')', '.'].includes(e.key)) {
                    if (e.key === '*' || e.key === '/') e.preventDefault();
                    appendOperator(e.key);
                }
            });
            
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Backspace') {
                    backspace();
                } else if (e.key === 'Escape') {
                    clearDisplay();
                }
            });
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
