import os

current_dir = os.getcwd()
models_dir = os.path.join(current_dir, "models")

print(f"Inspecting: {models_dir}")

if not os.path.exists(models_dir):
    print("ERROR: The 'models' folder does not exist!")
    print(f"Please create this folder: {models_dir}")
else:
    print("'models' folder found.")
    files = os.listdir(models_dir)
    
    if not files:
        print("ERROR: The 'models' folder is empty!")
    
    model_found = False
    for filename in files:
        file_path = os.path.join(models_dir, filename)
        
        if "llama" in filename.lower() or "gguf" in filename.lower():
            print(f"Found potential model: {filename}")
            
            if filename.endswith(".gguf.gguf"):
                new_name = "llama-3-8b.gguf"
                os.rename(file_path, os.path.join(models_dir, new_name))
                print(f"FIXED: Renamed '{filename}' to '{new_name}'")
                model_found = True
                
            elif filename != "llama-3-8b.gguf":
                new_name = "llama-3-8b.gguf"
                os.rename(file_path, os.path.join(models_dir, new_name))
                print(f"FIXED: Renamed '{filename}' to '{new_name}'")
                model_found = True
                
            elif filename == "llama-3-8b.gguf":
                print("SUCCESS: File is named correctly!")
                model_found = True

    if not model_found:
        print("ERROR: No file looking like a Llama model was found.")
        print("Please download the .gguf file and put it in the models folder.")