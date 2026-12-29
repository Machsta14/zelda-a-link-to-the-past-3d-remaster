# Makes zelda3_assets.dat from the player's own ROM:  python3 hd2d/prepare.py <ROM>
# Called by the game at its first start. Nothing leaves this computer.
import os, shutil, subprocess, sys, tempfile

def run(folder, rom):
    tool = os.path.join(folder, 'assets', 'restool.py')
    sys.path.insert(0, os.path.dirname(tool))
    for name in ('sprites', 'img', 'overworld', 'dungeon', 'sound'):
        os.makedirs(os.path.join(folder, 'assets', name), exist_ok=True)
    sys.argv = [tool, '--extract-from-rom', '-r', rom]
    import runpy
    runpy.run_path(tool, run_name='__main__')

def main():
    if len(sys.argv) != 2:
        sys.exit('usage: prepare.py <ROM>')
    rom = os.path.abspath(sys.argv[1])
    frozen = getattr(sys, 'frozen', False)
    folder = os.path.dirname(os.path.dirname(os.path.abspath(sys.executable if frozen else __file__)))
    try:
        import PIL, yaml
    except ImportError:
        if frozen:
            raise
        # Two small libraries are missing. They go into a folder of their own, the Python of the system stays as it is.
        env = os.path.join(folder, '.venv')
        python = os.path.join(env, 'Scripts', 'python.exe') if os.name == 'nt' else os.path.join(env, 'bin', 'python')
        if os.path.realpath(sys.prefix) == os.path.realpath(env):
            sys.exit('Pillow and PyYAML could not be installed.')
        if not os.path.exists(python):
            print('Preparing Python ...', flush=True)
            subprocess.check_call([sys.executable, '-m', 'venv', env])
        if subprocess.call([python, '-c', 'import PIL, yaml'], stderr=subprocess.DEVNULL):
            print('Loading Pillow and PyYAML ...', flush=True)
            subprocess.check_call([python, '-m', 'pip', 'install', '--disable-pip-version-check', '-r', os.path.join(folder, 'requirements.txt')])
        sys.exit(subprocess.call([python, os.path.abspath(__file__), rom]))
    if frozen:  # the finished program carries the tools in it. What they leave behind is not needed afterwards.
        target = os.path.join(os.getcwd(), 'zelda3_assets.dat')
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
            for name in ('assets', 'other'):
                shutil.copytree(os.path.join(sys._MEIPASS, name), os.path.join(work, name))
            run(work, rom)
            os.chdir(os.path.dirname(target))
            shutil.move(os.path.join(work, 'zelda3_assets.dat'), target)
    else:
        run(folder, rom)
    print('done')

main()
