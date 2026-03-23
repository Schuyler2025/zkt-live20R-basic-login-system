qmake -spec linux-g++ CONFIG+=debug CONFIG+=qml_debug -o Makefile ZKFPDemo.pro
make 
make clean
LD_LIBRARY_PATH=./libs ./ZKFPDemo
