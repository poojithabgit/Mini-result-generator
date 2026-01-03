from flask import Flask, request, jsonify, render_template_string
import numpy as np
import pandas as pd

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>VTU Result Generator</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #eef2f3; }
        .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0px 4px 15px rgba(0,0,0,0.1); max-width: 600px; margin: auto; }
        h1 { color: #003366; border-bottom: 2px solid #003366; padding-bottom: 10px; text-align: center; }
        input { margin-bottom: 10px; padding: 8px; width: 95%; border-radius: 4px; border: 1px solid #ccc; }
        button { padding: 12px 25px; cursor: pointer; border-radius: 5px; background-color: #003366; color: white; border: none; font-size: 16px; width: 100%; margin-top: 10px;}
        button:hover { background-color: #002244; }
        
        #result-container { 
            display: none;
            margin: 30px auto; 
            max-width: 700px;
            padding: 40px; 
            border: 2px solid #003366;
            position: relative;
            background-color: rgba(255, 255, 255, 0.95);
            border-radius: 8px;
            box-shadow: 0px 0px 20px rgba(0,0,0,0.2);
        }

        #result-container::before {
            content: "";
            position: absolute;
            top: 0; left: 0; width: 100%; height: 100%;
            /* Fixed URL to a real VTU Logo */
            background-image: url('upload.wikimedia.org');
            background-repeat: no-repeat;
            background-position: center;
            background-size: 300px;
            opacity: 0.1; 
            z-index: -1;
        }

        table { border-collapse: collapse; width: 100%; margin: 20px 0; }
        th, td { border: 1px solid #333; padding: 10px; text-align: center; }
        th { background-color: #003366; color: white; }
        .grade-box { font-weight: bold; font-size: 22px; padding: 5px 15px; border-radius: 5px; display: inline-block; color: white; }
        .Aplus { background-color: #2E8B57; } .A { background-color: #3CB371; }
        .B { background-color: #FFA500; } .C { background-color: #FF6347; } .D { background-color: #B22222; }
    </style>
</head>
<body>

<div class="container">
    <h1>VTU Result Portal</h1>
    <label>Student Name:</label><input id="name" placeholder="Enter Name">
    <label>USN (Roll Number):</label><input id="roll" placeholder="1VT21CS000">
    <h3>Subject Marks (0-100)</h3>
    <label>Maths:</label> <input type="number" id="math" value=" ">
    <label>DDCO:</label> <input type="number" id="ddco" value=" ">
    <label>Operating Systems:</label> <input type="number" id="os" value=" ">
    <label>Data Structures:</label> <input type="number" id="ds" value=" ">
    <label>Python:</label> <input type="number" id="python" value=" ">
    <button onclick="generateResult()">Generate Digital Marksheet</button>
</div>

<div id="result-container">
    <div id="content"></div>
</div>

<script>
function generateResult() {
    const data = {
        name: document.getElementById("name").value,
        roll: document.getElementById("roll").value,
        marks: {
            "Maths": parseInt(document.getElementById("math").value) || 0,
            "DDCO": parseInt(document.getElementById("ddco").value) || 0,
            "Operating Systems": parseInt(document.getElementById("os").value) || 0,
            "Data Structures": parseInt(document.getElementById("ds").value) || 0,
            "Python": parseInt(document.getElementById("python").value) || 0
        }
    };

    fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    })
    .then(res => res.json())
    .then(data => {
        const gradeClass = { "A+": "Aplus", "A": "A", "B": "B", "C": "C", "D": "D" }[data.grade];
        document.getElementById("result-container").style.display = "block";
        document.getElementById("content").innerHTML = `
            <center>
                <br>
                <h2 style="color:#003366; margin:5px;">VISVESVARAYA TECHNOLOGICAL UNIVERSITY</h2>
                <small>Belagavi, Karnataka</small>
            </center>
            <hr>
            <p><b>Student Name:</b> ${data.name}</p>
            <p><b>USN:</b> ${data.roll}</p>
            ${data.table}
            <div style="margin-top:20px; text-align:right;">
                <p><b>Total:</b> ${data.total} / 500</p>
                <p><b>Percentage:</b> ${data.percentage}%</p>
                <p><b>Grade:</b> <span class="grade-box ${gradeClass}">${data.grade}</span></p>
            </div>
        `;
    });
}
</script>
</body>
</html>"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/generate", methods=["POST"])
def generate_result():
    data = request.json
    name = data["name"]
    roll = data["roll"]
    marks = data["marks"] # This is an ordered dictionary from JSON

    marks_values = list(marks.values())
    subjects = list(marks.keys())
    
    total = int(sum(marks_values))
    percentage = round((total / 500) * 100, 2)

    if percentage >= 90: grade = "A+"
    elif percentage >= 75: grade = "A"
    elif percentage >= 60: grade = "B"
    elif percentage >= 50: grade = "C"
    else: grade = "D"

    # Match subject codes to the number of subjects sent
    codes = ["BMATS301", "BCS302", "BCS303", "BCS304", "BCS306B"]

    df = pd.DataFrame({
        "Subject Code": codes,
        "Subject Name": subjects,
        "Marks": marks_values
    })

    table_html = df.to_html(index=False, classes='vtu-table')

    return jsonify({
        "name": name, "roll": roll, "total": total,
        "percentage": percentage, "grade": grade, "table": table_html
    })

if __name__ == "__main__":
    app.run(debug=True)
