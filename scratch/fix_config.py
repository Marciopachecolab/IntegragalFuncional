import re

file_path = r'c:\Users\marci\Downloads\Integragal - Backup - 20260128_151811\ui\modules\tela_configuracoes.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Substituir CTkLabel por ter text_color=Theme.TEXT_PRIMARY
# Para os que tem text_color='gray', mudar para Theme.TEXT_PRIMARY
content = content.replace('text_color="gray"', 'text_color=Theme.TEXT_PRIMARY')
content = content.replace("text_color='gray'", "text_color=Theme.TEXT_PRIMARY")

# Adicionar import do Theme se nao tiver no escopo global
if 'from ui.theme import Theme' not in content:
    content = content.replace('import customtkinter as ctk', 'import customtkinter as ctk\nfrom ui.theme import Theme')

# Inserir text_color=Theme.TEXT_PRIMARY nos CTkLabel que nao tem text_color definido
def label_replacer(match):
    s = match.group(0)
    if 'text_color' not in s:
        # inserir no final, antes do )
        return s[:-1] + ', text_color=Theme.TEXT_PRIMARY)'
    return s

content = re.sub(r'ctk\.CTkLabel\([^)]+\)', label_replacer, content)

# Check also CTkRadioButton, CTkSwitch, CTkComboBox, etc.
def generic_replacer(match):
    s = match.group(0)
    if 'text_color' not in s:
        return s[:-1] + ', text_color=Theme.TEXT_PRIMARY)'
    return s

for widget_type in ['CTkSwitch', 'CTkComboBox', 'CTkSlider', 'CTkEntry']:
    pattern = r'ctk\.' + widget_type + r'\([^)]+\)'
    content = re.sub(pattern, generic_replacer, content)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed tela_configuracoes.py')

# Fix IGSidebarMenu directly inside ui/components/base_components.py
file_path_bc = r'c:\Users\marci\Downloads\Integragal - Backup - 20260128_151811\ui\components\base_components.py'
with open(file_path_bc, 'r', encoding='utf-8') as f:
    content_bc = f.read()

# Instead of relying on fg_color="transparent", force text_color to always be TEXT_PRIMARY when unselected,
# BUT also force text_color_disabled just in case
if 'fg_color="transparent",' in content_bc and 'Theme.TEXT_PRIMARY' in content_bc:
    content_bc = content_bc.replace(
        'fg_color="transparent",\n                    text_color=Theme.TEXT_PRIMARY',
        'fg_color="transparent",\n                    text_color="#000000"'
    )

with open(file_path_bc, 'w', encoding='utf-8') as f:
    f.write(content_bc)
print('Fixed base_components.py')
