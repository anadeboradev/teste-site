from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_super_segura_aqui'

# Dados em memória (em produção, use banco de dados)
doces = [
    {'id': 1, 'nome': 'Brigadeiro', 'preco': 2.50, 'descricao': 'Delicioso brigadeiro de chocolate', 'emoji': '🍫'},
    {'id': 2, 'nome': 'Beijinho', 'preco': 2.50, 'descricao': 'Beijinho de coco cremoso', 'emoji': '🥥'},
    {'id': 3, 'nome': 'Cupcake', 'preco': 5.00, 'descricao': 'Cupcake decorado com buttercream', 'emoji': '🧁'},
]

usuarios = {
    'admin': {'senha': 'admin123', 'role': 'admin'},
    'user': {'senha': 'user123', 'role': 'user'}
}

# Decorador para verificar login
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario' not in session:
            flash('Você precisa fazer login!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Decorador para verificar admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario' not in session or session.get('role') != 'admin':
            flash('Acesso negado! Apenas administradores.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Rotas
@app.route('/')
def index():
    return render_template('index.html', doces=doces)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        senha = request.form['senha']
        
        if usuario in usuarios and usuarios[usuario]['senha'] == senha:
            session['usuario'] = usuario
            session['role'] = usuarios[usuario]['role']
            flash(f'Bem-vindo, {usuario}! 🎉', 'success')
            return redirect(url_for('index'))
        else:
            flash('Usuário ou senha incorretos! 😞', 'danger')
    
    return render_template('login.html')

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('Logout realizado com sucesso! 👋', 'success')
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
@admin_required
def admin():
    return render_template('admin.html', doces=doces)

@app.route('/admin/criar', methods=['POST'])
@login_required
@admin_required
def admin_criar():
    novo_id = max([d['id'] for d in doces], default=0) + 1
    doce = {
        'id': novo_id,
        'nome': request.form['nome'],
        'preco': float(request.form['preco']),
        'descricao': request.form['descricao'],
        'emoji': request.form['emoji']
    }
    doces.append(doce)
    flash(f'Doce "{doce["nome"]}" adicionado com sucesso! 🎉', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_editar(id):
    doce = next((d for d in doces if d['id'] == id), None)
    if not doce:
        flash('Doce não encontrado! 😞', 'danger')
        return redirect(url_for('admin'))
    
    if request.method == 'POST':
        doce['nome'] = request.form['nome']
        doce['preco'] = float(request.form['preco'])
        doce['descricao'] = request.form['descricao']
        doce['emoji'] = request.form['emoji']
        flash(f'Doce "{doce["nome"]}" atualizado com sucesso! ✨', 'success')
        return redirect(url_for('admin'))
    
    return render_template('editar.html', doce=doce)

@app.route('/admin/deletar/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_deletar(id):
    global doces
    doce = next((d for d in doces if d['id'] == id), None)
    if doce:
        doces = [d for d in doces if d['id'] != id]
        flash(f'Doce "{doce["nome"]}" deletado com sucesso! 🗑️', 'success')
    else:
        flash('Doce não encontrado! 😞', 'danger')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)