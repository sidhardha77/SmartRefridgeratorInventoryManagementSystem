from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS  
import torch
from PIL import Image
from collections import Counter
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import cv2
import time

app = Flask(__name__)
CORS(app)
# Load the YOLOv5 model
model = torch.hub.load('ultralytics/yolov5:v6.0', 'yolov5s')

@app.route('/')
def index():
    return render_template('BRO.html')

@app.route('/detect_objects', methods=['POST'])
def detect_objects():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'})

    # Load the image
    img = Image.open(file)

    # Perform inference
    results = model(img)

    # Count the number of each type of item
    item_types = [results.names[int(results.xyxy[0][i][-1])] for i in range(len(results.xyxy[0]))]
    item_counts = Counter(item_types)

    # Prepare results for JSON response
    response_data = {
        'total_items': len(results.xyxy[0]),
        'item_counts': dict(item_counts)
    }

    return jsonify(response_data)

@app.route('/gdetect_objects', methods=['POST'])
def gdetect_objects():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'})

    # Load the image
    img = Image.open(file)
    print('Hey')

    # Perform inference (similar to /detect_objects route)
    results = model(img)

    # Count the number of each type of item
    item_types = [results.names[int(results.xyxy[0][i][-1])] for i in range(len(results.xyxy[0]))]
    item_counts = Counter(item_types)
    print(item_types)
    print(item_counts)

    # Prepare results for JSON response
    response_data = {
        'total_items': len(results.xyxy[0]),
        'item_counts': dict(item_counts)
    }

    return jsonify(response_data)

@app.route('/send', methods=['POST'])
def sendPhoneNumber():
    data = request.get_json()
    cart = data.get('cart')
    email = data.get('email')
    print(cart)

    email_sender = 'yourefrigerator24@gmail.com'
    email_password = 'nlna uyws ejgh fvfn'
    email_receiver = email

    body = """
    <html>
    <head>
        <style>
            table {
                border-collapse: collapse;
                width: 100%;
            }
            th, td {
                border: 1px solid #dddddd;
                text-align: left;
                padding: 8px;
            }
            th {
                background-color: #f2f2f2;
            }
            a {
                color: blue;
                text-decoration: underline;
            }
        </style>
    </head>
    <body>
        <h2>Cart Items</h2>
        <table>
            <tr>
                <th>Item</th>
                <th>Quantity</th>
                <th>Link</th>
            </tr>
    """

    for item in cart:
        item_name = item['item']
        item_quantity = item['quantity']
        item_link = f"<a href='https://www.bigbasket.com/ps/?q={item_name}&nc=as'>Buy Now</a>"
        body += f"""
            <tr>
                <td>{item_name}</td>
                <td>{item_quantity}</td>
                <td>{item_link}</td>
            </tr>
        """

    body += """
        </table>
    </body>
    </html>
    """

    msg = MIMEMultipart()
    msg['From'] = email_sender
    msg['To'] = email_receiver
    msg['Subject'] = 'Your Refrigerator Cart Details'
    msg.attach(MIMEText(body, 'html'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(email_sender, email_password)
        server.sendmail(email_sender, email_receiver, msg.as_string())
        server.quit()

        print('Mail sent successfully')
        response = {'message': 'Mail sent successfully'}
        return jsonify(response)
    except Exception as e:
        print('Error:', e)
        response = {'message': 'Failed to send mail'}
        return jsonify(response), 500



if __name__ == '__main__':
    app.run(debug=True)
