.PHONY: install build-hip test benchmark lint clean

HIPCC ?= hipcc
HIP_FLAGS ?= -O3 --amdgpu-target=gfx942,gfx90a

install:
	pip install -r requirements.txt

build-hip:
	@echo "Compiling HIP kernels..."
	$(HIPCC) $(HIP_FLAGS) -c vulcan_crypt/kernels/md5_kernel.hip -o build/md5_kernel.o
	$(HIPCC) $(HIP_FLAGS) -c vulcan_crypt/kernels/sha256_kernel.hip -o build/sha256_kernel.o
	@echo "Kernels compiled."

test:
	pytest tests/ -v

benchmark:
	python -m vulcan_crypt.benchmark --duration 60

lint:
	flake8 vulcan_crypt/ --max-line-length=120

clean:
	rm -rf build/ dist/ *.egg-info/
	rm -f sessions/*.json
