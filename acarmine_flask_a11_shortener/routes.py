#!/usr/bin/env python3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

import os
URLS_FILE = os.path.join(app.root_path, 'urls.txt')

#URL_Shortener logic
def make_shortcode(url):
    code = ""
    for ch in url:
        if ch.isalpha():
            code += ch.lower()
    while len(code) > 8:
        folded = ""
        for i in range(0, len(code) - 1, 2):
            a = ord(code[i])
            b = ord(code[i + 1])
            avg = (a + b) // 2
            folded += chr(avg)
        code = folded
    return code

def load_links():
    links = {}
    if not os.path.exists(URLS_FILE):
        return links
    with open(URLS_FILE, 'r') as f:
        for line in f:
            if not line.strip():
                continue
            code, url = line.split()
            links[code] = url
    return links

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')
@app.route('/create', methods=['POST', 'GET'])
def create():
    if request.method == 'POST':
        url = request.form['url']
        code = make_shortcode(url)
        with open(URLS_FILE, 'a') as f:
            f.write(f"{code} {url}\n")
        short_url = request.host_url + "go/" + code
        return render_template('shortened.html', original=url, short_url=short_url)
    return render_template('create.html')
@app.route('/directory')
def directory():
    return render_template('directory.html', links=load_links())
@app.route('/go/<shortid>')
def go(shortid):
    links = load_links()
    if shortid in links:
        return redirect(links[shortid])
    else:
        return render_template('oops.html', shortid=shortid), 404
@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404
@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=13226, debug=True)
