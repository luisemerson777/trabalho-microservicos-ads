from flask import Flask, render_template, request, flash, redirect, url_for
from abc import ABC, abstractmethod
from datetime import datetime
import requests
import sqlite3

app = Flask(__name__)
app.secret_key = 'chave_ultra_secreta'
USERS_API = "http://users_service:5001/users"

class Pedido(ABC):
    @abstractmethod
    def get_detalhes(self): pass
    @abstractmethod
    def get_icone(self): pass

class PedidoFisico(Pedido):
    def get_detalhes(self): return "Separação no estoque + Envio via Transportadora"
    def get_icone(self): return "bi-box-seam"

class PedidoDigital(Pedido):
    def get_detalhes(self): return "Envio automático de licença por E-mail"
    def get_icone(self): return "bi-cloud-download"

class PedidoServico(Pedido):
    def get_detalhes(self): return "Agendamento de consultor especializado"
    def get_icone(self): return "bi-calendar-check"

class FactoryPedido:
    @staticmethod
    def criar(tipo):
        tipos = {"fisico": PedidoFisico, "digital": PedidoDigital, "servico": PedidoServico}
        classe = tipos.get(tipo)
        return classe() if classe else None

def init_db():
    conn = sqlite3.connect('orders.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS orders
                    (id INTEGER PRIMARY KEY, cliente_nome TEXT, produto TEXT, tipo TEXT, desc TEXT, icone TEXT, data TEXT)''')
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect('orders.db')
    cursor = conn.execute('SELECT tipo FROM orders')
    pedidos = cursor.fetchall()
    conn.close()
    total, fisicos, digitais, servicos = len(pedidos), 0, 0, 0
    for p in pedidos:
        if p[0] == 'fisico': fisicos += 1
        elif p[0] == 'digital': digitais += 1
        elif p[0] == 'servico': servicos += 1
    return render_template('dashboard.html', total=total, fisicos=fisicos, digitais=digitais, servicos=servicos)

@app.route('/novo', methods=['GET', 'POST'])
def novo_pedido():
    if request.method == 'POST':
        cliente, produto, tipo = request.form['cliente'], request.form['produto'], request.form['tipo']
        try:
            requests.post(USERS_API, json={'nome': cliente}, timeout=2)
        except:
            pass
        obj = FactoryPedido.criar(tipo)
        if obj:
            dt = datetime.now().strftime("%d/%m %H:%M")
            conn = sqlite3.connect('orders.db')
            conn.execute('INSERT INTO orders (cliente_nome, produto, tipo, desc, icone, data) VALUES (?, ?, ?, ?, ?, ?)',
                         (cliente, produto, tipo, obj.get_detalhes(), obj.get_icone(), dt))
            conn.commit()
            conn.close()
            flash(f"Pedido de {cliente} criado!", "success")
            return redirect(url_for('historico'))
    return render_template('novo_pedido.html')

@app.route('/historico')
def historico():
    conn = sqlite3.connect('orders.db')
    cursor = conn.execute('SELECT cliente_nome, produto, tipo, desc, icone, data FROM orders ORDER BY id DESC')
    pedidos = [{'cliente': r[0], 'produto': r[1], 'tipo': r[2], 'desc': r[3], 'icone': r[4], 'data': r[5]} for r in cursor.fetchall()]
    conn.close()
    return render_template('historico.html', pedidos=pedidos)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5002)