import ui
from juego import jugar


def main():
    ui.inicializar_ui()
    while jugar():
        pass


if __name__ == "__main__":
    main()
