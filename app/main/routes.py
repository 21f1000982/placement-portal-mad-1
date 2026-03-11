from flask import render_template, request, redirect, url_for, flash
from app.main import main

@main.route('/')
def index():
    return render_template('index.html')