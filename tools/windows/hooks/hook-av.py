from PyInstaller.utils.hooks import collect_delvewheel_libs_directory, collect_submodules


datas, binaries = collect_delvewheel_libs_directory("av")
hiddenimports = collect_submodules("av")
