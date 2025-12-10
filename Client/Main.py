import json
language = {}

def load_lang(language):
    try:
        lang_file = json.loads(open("Langs\\" + language + ".lng", encoding="utf-8").read())
        print(lang_file["SelectedLanguage"])
        return lang_file
    except FileNotFoundError:
        print("Not Found Language File")

try:
    config_client = open('client.cfg', encoding="utf-8")
except FileNotFoundError:
    language = load_lang("en")

    print(language["NotFoundClientConfig"])

try:
    config_server = open('server.cfg')
except FileNotFoundError:
    print(language["NotFoundServerConfig"])

