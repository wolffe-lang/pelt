import os

value = os.environ.get("BASH_FUNC_demo%%", "")
print("function-env=" + ("absent" if not value else
      "definition" if value.startswith("() {") and value.rstrip().endswith("}") else "wrong"))
print("scalar=<" + os.environ.get("demo", "unset") + ">")
