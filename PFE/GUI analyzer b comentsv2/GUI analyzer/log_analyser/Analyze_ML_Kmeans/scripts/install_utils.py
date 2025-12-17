import subprocess  # Pour exécuter des commandes système, comme installer un package via pip
import sys  # Pour accéder à l'interpréteur Python courant
import importlib  # Pour importer dynamiquement un module

# Fonction pour installer un paquet s'il n'est pas installé, puis l'importer
def install_and_import(package_name, import_name=None):
    """
    Installe et importe un package.
    :param package_name: Le nom du package à installer via pip.
    :param import_name: Le nom du module à importer (s'il est différent du nom du package).
    :return: Le module importé.
    """
    if import_name is None:  # Si aucun nom d'import n'est fourni, utiliser le nom du package
        import_name = package_name
    try:
        return importlib.import_module(import_name)  # Tente d'importer le module
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])  # Si échec, installer le package
        return importlib.import_module(import_name)  # Puis réessayer l'importation
