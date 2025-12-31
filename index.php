<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Vulnerable Web Application - Test Interface</title>
    <style>
        body {
            font-family: 'Courier New', monospace;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            margin: 0;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 600px;
            width: 100%;
            padding: 40px;
        }
        h1 {
            color: #667eea;
            text-align: center;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #888;
            font-size: 14px;
            margin-bottom: 30px;
        }
        .section {
            margin-bottom: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .section h2 {
            color: #333;
            font-size: 18px;
            margin-top: 0;
            margin-bottom: 15px;
        }
        .button {
            display: inline-block;
            padding: 12px 24px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            transition: all 0.3s ease;
            border: none;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
        }
        .button:hover {
            background: #5568d3;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        .input-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            color: #555;
            font-weight: bold;
        }
        input[type="text"] {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            box-sizing: border-box;
            transition: border-color 0.3s ease;
        }
        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
        }
        .warning {
            background: #fff3cd;
            border-left-color: #ffc107;
            color: #856404;
            font-size: 13px;
            padding: 10px;
            margin-top: 20px;
            border-radius: 5px;
        }
        .example {
            background: #e7f3ff;
            padding: 10px;
            border-radius: 5px;
            margin-top: 10px;
            font-size: 13px;
        }
        .example code {
            background: #d4e9ff;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Vulnerable Web Application</h1>
        <p class="subtitle">SOC AI Lab - Test Interface</p>

        <!-- Quick Links Section -->
        <div class="section">
            <h2>📌 Quick Access</h2>
            <a href="vuln.php?page=welcome" class="button">View Welcome Page</a>
        </div>

        <!-- Custom Page Section -->
        <div class="section">
            <h2>🔍 Custom Page Fetch</h2>
            <form action="vuln.php" method="POST">
                <div class="input-group">
                    <label for="page">Enter page name to fetch:</label>
                    <input type="text" id="page" name="page" placeholder="e.g., about, contact, welcome" required>
                </div>
                <button type="submit" class="button">Fetch Page</button>
            </form>
            
            <div class="example">
                <strong>Examples to try:</strong><br>
                • Safe: <code>about</code>, <code>welcome</code>, <code>contact</code><br>
                • Test LFI: <code>../../etc/passwd</code>, <code>../../../etc/hosts</code>
            </div>
        </div>

        <div class="warning">
            ⚠️ <strong>Warning:</strong> This is intentionally vulnerable for testing purposes. 
            Monitor the SOC Dashboard at <a href="http://localhost:9999" target="_blank">localhost:9999</a> 
            to see AI threat detection in action.
        </div>
    </div>
</body>
</html>
