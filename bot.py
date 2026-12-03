import os                     # traz o módulo do sistema. Usado pra os.getenv
from dotenv import load_dotenv    # traz só a função que lê o arquivo .env
from telegram import Update         #Update oque aconteceu (mensagem,clique,etc )   
from telegram import InlineKeyboardButton,InlineKeyboardMarkup # classes do buton e teclado
from telegram.ext import ApplicationBuilder,filters,CommandHandler,CallbackQueryHandler,ContextTypes,MessageHandler # pega a função de clique na biblioteca 

load_dotenv() #carrega  o .env
TOKEN = os.getenv("TELEGRAM_TOKEN") #pega o token  do ambiente e guarda na variavel TOKEN

PRECOS = {      #Lista de Preços
   "corte":       30,
   "barba":       50,
   "sombracelha": 40,
   "pigmentacao": 80,
}
teclado_servicos =[  #lista de serviços 
   [InlineKeyboardButton("Corte",callback_data="corte")],   #Texto visivel: "Corte" (o que o usuário vê)
   [InlineKeyboardButton("Barba",callback_data="barba")],     #callback_data:  "corte" o oque o ot recebe, e a chave  que o if vai comparar 
   [InlineKeyboardButton("Sombracelha",callback_data="sombracelha")],
   [InlineKeyboardButton("Pigmentação",callback_data="pigmentacao")],
   [InlineKeyboardButton("FInalizar",callback_data="finalizar")],
   [InlineKeyboardButton("Limpar", callback_data="limpar")],

]
teclado =[                                                      #lista de listas = cada lista interna é uma linha de botoẽos 
     [InlineKeyboardButton("Agendar", callback_data="agendar")],  #botão visivel "Agendar"; callback_data é o codigo ue o bot recebe quando clicado 
     [InlineKeyboardButton("Serviços", callback_data="servicos")],
  ]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):# função que roda no /start. async = pode usar await
  context.user_data["carrinho"] = {}  #Novo Carrinho
  
  await update.message.reply_text(  # responde a mensagem com o teclado anexado. await = espera sem  travar.
     "Olá! O que você deseja?",
     reply_markup= InlineKeyboardMarkup(teclado)
  )
 
async def botao(update: Update, context: ContextTypes.DEFAULT_TYPE):

   if "carrinho" not in context.user_data: #cria  carrinho invisivel pra esse usuario 
      context.user_data["carrinho"] = {}
   carrinho = context.user_data["carrinho"] #atalho pra não repetir

   consulta = update.callback_query  # é o "toque" que chegou. ele guarda. tudo sobre o botão 
   await consulta.answer()  # avisa o Telegramm "recebi o toque" sem ele, o botão fica com um relogio girando

   if consulta.data =="servicos":   #se serviço for chamado
      await  consulta.edit_message_text (
      "Qual Serviço Deseja?",
      reply_markup = InlineKeyboardMarkup(teclado_servicos)
      
      )

   elif consulta.data== "agendar":
       
       await consulta.edit_message_text(
          "📅 Agendamento\n\n"
          "Dias Disponiveis: Dia 1, Dia 2, Dia 7, Dia 9\n"
          "Horários: 16:00 e 18:00"
       )

   elif consulta.data in PRECOS:      #Pega Todos Os Serviços
      if consulta.data in carrinho:
         carrinho[consulta.data]+= 1
      else:
         carrinho [consulta.data] = 1
      total = sum(PRECOS[k] * q for k, q in carrinho.items())

   elif consulta.data =="limpar":
      context.user_data["carrinho"] = {} #zera o carrinho
      await consulta.edit_message_text(
         "Carrinho Limpo! \n\nEscolha Um Serviço:",
         reply_markup=InlineKeyboardMarkup(teclado_servicos)
      )

   elif consulta.data == "finalizar":

      await consulta.edit_message_text (
         f"Adicionado ! \n\n"
         f"Carrinho: {carrinho}\n"
         f"Total: R$ {total}",
         reply_markup=InlineKeyboardMarkup(teclado_servicos)
      )
   
    


app = ApplicationBuilder().token(TOKEN).build()   # cria o bot usando o token
app.add_handler(MessageHandler(filters.TEXT,start)) #quando chegar a mensagem de texto, chame start
app.add_handler(CallbackQueryHandler(botao))   # chama a função do botão
app.run_polling ()             # liga  o bot. fica perguntando ao Telegram se há novidades(loop infinito).

