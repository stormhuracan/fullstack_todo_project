from fastapi.templating import Jinja2Templates


todo_templates = Jinja2Templates(directory="app/templates/todo")
register_templates = Jinja2Templates(directory="app/templates/auth/register")
login_templates = Jinja2Templates(directory="app/templates/auth/login")
auth_templates = Jinja2Templates(directory="app/templates/auth")
