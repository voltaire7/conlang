import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/conlang/tools')
import translate, re
it=translate.Translator()
T=open('/home/user/conlang/texts/texts.txt').read()
print(T[:1500]); print(len(T.split()))
for l in it.text("The old man eats warm bread. The dog that the woman fears bites the man. She gives him a book. The dead man wants bread. Every dog sleeps."): print(l)
