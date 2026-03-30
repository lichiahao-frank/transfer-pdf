#!/usr/bin/env python3
import os
import uvicorn

# Ensure cairocffi can find homebrew's cairo library on macOS
if not os.environ.get("DYLD_LIBRARY_PATH"):
    homebrew_lib = "/opt/homebrew/lib"
    if os.path.exists(os.path.join(homebrew_lib, "libcairo.2.dylib")):
        os.environ["DYLD_LIBRARY_PATH"] = homebrew_lib

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
