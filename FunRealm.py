import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
import openai
import json
import os
from datetime import datetime
from collections import defaultdict
from kivy.uix.floatlayout import FloatLayout 

Window.clearcolor = (1, 1, 1, 1)
openai.api_key = "openAI_key"

RESPONSES_FILE = "respostas_alunos.json"
QUESTIONS_FILE = "perguntas.json"

if not os.path.exists(RESPONSES_FILE):
    with open(RESPONSES_FILE, "w") as f:
        json.dump([], f)

cycles = {
    "Hard Fun": ["Frustração", "Fiero", "Alívio"],
    "Easy Fun": ["Curiosidade", "Surpresa", "Maravilhamento", "Reverência"],
    "Serious Fun": ["Relaxamento", "Foco Zen", "Empolgação"],
    "People Fun": ["Admiração", "Amiero", "Diversão", "Amici"]
}
last_feedback_stage = {ptype: 0 for ptype in cycles.keys()}
questions = []

def salvar_resposta(resposta):
    with open(RESPONSES_FILE, "r") as f:
        data = json.load(f)
    data.append(resposta)
    with open(RESPONSES_FILE, "w") as f:
        json.dump(data, f, indent=2)

def carregar_respostas():
    with open(RESPONSES_FILE, "r") as f:
        return json.load(f)

def salvar_perguntas(perguntas):
    with open(QUESTIONS_FILE, "w") as f:
        json.dump(perguntas, f, indent=2)

def carregar_perguntas():
    if os.path.exists(QUESTIONS_FILE):
        with open(QUESTIONS_FILE, "r") as f:
            return json.load(f)
    return []

def apagar_respostas():
    with open(RESPONSES_FILE, "w") as f:
        json.dump([], f, indent=2)

def extrair_letra_correta(pergunta):
    for linha in pergunta.split('\n'):
        if 'correta:' in linha.lower():
            letra = linha.split(':')[-1].strip().lower()
            return letra[0] if letra else ""
    return ""

class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        container = BoxLayout(orientation='vertical', padding=40, spacing=20, size_hint=(0.8, 0.6), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.login_input = TextInput(hint_text='Login', size_hint=(1, None), height=50)
        self.senha_input = TextInput(hint_text='Senha', password=True, size_hint=(1, None), height=50)
        entrar_button = Button(text='Entrar', size_hint=(1, None), height=50, on_press=self.verificar_login)
        container.add_widget(Label(text='Login ou Acesso Aluno', size_hint=(1, None), height=40))
        container.add_widget(self.login_input)
        container.add_widget(self.senha_input)
        container.add_widget(entrar_button)
        self.add_widget(container)

    def verificar_login(self, instance):
        if self.login_input.text == "prof" and self.senha_input.text == "1234":
            self.manager.current = "professor"
        else:
            self.manager.current = "aluno"
            self.manager.get_screen("aluno").iniciar_quiz()

class ProfessorScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        self.text_input = TextInput(hint_text='Insira o texto base', size_hint=(1, 0.5))
        layout.add_widget(self.text_input)
        layout.add_widget(Button(text='Gerar Perguntas', size_hint_y=None, height=40, on_press=self.gerar_perguntas))
        layout.add_widget(Button(text='Ver Desempenho dos Alunos', size_hint_y=None, height=40, on_press=self.ver_resumo))
        layout.add_widget(Button(text='Apagar Respostas', size_hint_y=None, height=40, on_press=self.apagar_respostas))
        self.resultado = Label(text='', size_hint_y=None, height=40)
        layout.add_widget(self.resultado)
        self.add_widget(layout)

    def gerar_perguntas(self, instance):
        texto = self.text_input.text
        prompt = f"Gere 5 perguntas de múltipla escolha com 4 opções (a, b, c, d) e indique a correta com 'correta:' sobre o seguinte texto:\n{texto}"
        try:
            resposta = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}]
            )
            global questions
            resultado_texto = resposta.choices[0].message.content
            questions = resultado_texto.strip().split("\n\n")
            salvar_perguntas(questions)
            self.resultado.text = "Perguntas geradas com sucesso."
        except Exception as e:
            self.resultado.text = f"Erro: {str(e)}"

    def ver_resumo(self, instance):
        respostas = carregar_respostas()
        if not respostas:
            Popup(title='Resumo', content=Label(text='Nenhuma resposta registrada ainda.'), size_hint=(0.8, 0.4)).open()
            return

        detalhes_por_aluno = defaultdict(list)

        for r in respostas:
            aluno = r['aluno']
            resposta = r['resposta'].strip().lower()
            pergunta = r['pergunta']
            correta = extrair_letra_correta(pergunta)
            enunciado = pergunta.strip().split('\n')[0]

            if resposta == correta:
                detalhes_por_aluno[aluno].append(f"✅ {enunciado}")
            else:
                detalhes_por_aluno[aluno].append(f"❌ {enunciado}\n   • Escolheu: {resposta}\n   • Correta: {correta}")

        conteudo = BoxLayout(orientation='vertical', padding=10, spacing=10, size_hint_y=None)
        conteudo.bind(minimum_height=conteudo.setter('height'))

        for aluno, respostas_detalhadas in detalhes_por_aluno.items():
            conteudo.add_widget(Label(text=f"[b]{aluno}[/b]", markup=True, size_hint_y=None, height=30))
            for detalhe in respostas_detalhadas:
                conteudo.add_widget(Label(text=detalhe, size_hint_y=None, height=80, text_size=(Window.width * 0.8, None), halign='left'))

        scroll = ScrollView(size_hint=(1, 1))
        scroll.add_widget(conteudo)

        popup_layout = BoxLayout(orientation='vertical')
        popup_layout.add_widget(scroll)
        popup_layout.add_widget(Button(text='Fechar', size_hint_y=None, height=40, on_press=lambda x: popup.dismiss()))

        popup = Popup(title='Resumo Detalhado dos Alunos', content=popup_layout, size_hint=(0.95, 0.9))
        popup.open()

    def apagar_respostas(self, instance):
        apagar_respostas()
        Popup(title="Sucesso", content=Label(text="Respostas apagadas com sucesso."), size_hint=(0.8, 0.4)).open()


class AlunoScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = FloatLayout()

        self.nome_input = TextInput(
            hint_text='Seu nome',
            size_hint=(0.6, None),
            height=60,
            pos_hint={'center_x': 0.5, 'top': 0.95}
        )

        self.tipo_spinner = Spinner(
            text='Selecione o tipo de jogador',
            values=list(cycles.keys()),
            size_hint=(0.6, None),
            height=60,
            pos_hint={'center_x': 0.5, 'top': 0.86},
            background_color=(0.2, 0.2, 0.2, 1),
            color=(1, 1, 1, 1)
        )

        self.pergunta_label = Label(
            text='Pergunta aparecerá aqui',
            size_hint=(0.8, None),
            height=100,
            pos_hint={'center_x': 0.5, 'top': 0.76},
            text_size=(Window.width * 0.75, None),
            halign='left',
            valign='top',
            color=(0, 0, 0, 1)
        )
        self.pergunta_label.bind(texture_size=lambda instance, value: setattr(instance, 'height', value[1]))

        self.opcoes_layout = BoxLayout(
            orientation='vertical',
            spacing=10,
            size_hint=(0.8, None),
            height=300,
            pos_hint={'center_x': 0.5, 'top': 0.65}
        )

        layout.add_widget(self.nome_input)
        layout.add_widget(self.tipo_spinner)
        layout.add_widget(self.pergunta_label)
        layout.add_widget(self.opcoes_layout)
        self.add_widget(layout)

        self.index = 0
        self.quiz_finalizado = False

    def iniciar_quiz(self):
        global questions
        self.index = 0
        self.quiz_finalizado = False
        self.nome_input.text = ''
        self.tipo_spinner.text = 'Selecione o tipo de jogador'
        self.pergunta_label.text = ''
        self.opcoes_layout.clear_widgets()

        questions.clear()
        perguntas_salvas = carregar_perguntas()
        if perguntas_salvas:
            questions.extend(perguntas_salvas)
            self.mostrar_pergunta()
        else:
            self.pergunta_label.text = "Aguardando o professor gerar as perguntas."

    def mostrar_pergunta(self):
        self.opcoes_layout.clear_widgets()
        if self.index >= len(questions):
            self.pergunta_label.text = "Fim do quiz. Obrigado!"
            self.quiz_finalizado = True
            return

        pergunta_atual = questions[self.index].strip().split("\n")
        enunciado = pergunta_atual[0] if pergunta_atual else "Pergunta não encontrada"
        self.pergunta_label.text = enunciado

        for linha in pergunta_atual[1:]:
            if linha.strip().startswith(('a)', 'b)', 'c)', 'd)')):
                botao = Button(text=linha.strip(), size_hint_y=None, height=40)
                letra = linha.strip()[0].lower()
                botao.bind(on_press=lambda instance, l=letra: self.registrar_resposta(l))
                self.opcoes_layout.add_widget(botao)

    def registrar_resposta(self, resposta):
        if self.quiz_finalizado:
            return

        nome = self.nome_input.text.strip()
        tipo = self.tipo_spinner.text

        if not nome or tipo not in cycles:
            Popup(
                title="Erro",
                content=Label(text="Preencha seu nome e selecione o tipo de jogador."),
                size_hint=(0.8, 0.4)
            ).open()
            return

        pergunta_atual = questions[self.index]
        letra_correta = extrair_letra_correta(pergunta_atual)
        acertou = resposta == letra_correta

        salvar_resposta({
            "aluno": nome,
            "tipo_jogador": tipo,
            "resposta": resposta,
            "pergunta": pergunta_atual,
            "timestamp": datetime.now().isoformat()
        })

        # Exibir feedback e avançar só depois
        self.gerar_feedback(tipo, acertou)

    def gerar_feedback(self, tipo_jogador, acertou):
        estagios = cycles[tipo_jogador]
        estagio = estagios[last_feedback_stage[tipo_jogador] % len(estagios)]
        last_feedback_stage[tipo_jogador] += 1

        prompt = (
            f"Como um coach motivacional do tipo {tipo_jogador}, escreva um feedback emocional "
            f"baseado no estágio '{estagio}' após o aluno responder {'corretamente' if acertou else 'incorretamente'}."
        )

        try:
            resposta = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}]
            )
            feedback = resposta.choices[0].message.content
        except Exception as e:
            feedback = f"Erro ao gerar feedback: {str(e)}"

        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)

        label = Label(
            text=feedback,
            text_size=(Window.width * 0.8, None),
            size_hint_y=None,
            halign='left',
            valign='top',
            color=(0, 0, 0, 1)
        )
        label.bind(texture_size=lambda instance, value: setattr(instance, 'height', value[1]))
        layout.add_widget(label)

        btn = Button(text="Continuar", size_hint_y=None, height=50)

        def fechar_e_avancar(instance):
            popup.dismiss()
            self.index += 1
            self.mostrar_pergunta()

        btn.bind(on_press=fechar_e_avancar)
        layout.add_widget(btn)

        popup = Popup(title="Feedback Personalizado", content=layout, size_hint=(0.9, 0.7))
        popup.open()



class QuizApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(ProfessorScreen(name="professor"))
        sm.add_widget(AlunoScreen(name="aluno"))
        return sm

if __name__ == '__main__':
    QuizApp().run()
