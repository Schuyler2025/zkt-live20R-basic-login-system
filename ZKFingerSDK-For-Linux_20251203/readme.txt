1.demo: 
    SDK api接口调用实例，demo源码工程支持重新编译,供二次开发集成参考使用。
    QT  : 从libs目录下拷贝系统架构对应的SDK库到工程目录libs下，root用户终端运行指令 ./run.sh
          注：QT工程可能因为系统QT环境的某些因素导致重新编译不通过，可以拷贝工程bin目录下已经编译好的ZKFPDemo ZKFingerDemo替换工
             程目录下的ZKFPDemo ZKFingerDemo。修改run.sh脚本文件，#号注释qmake重编译相关指令,然后root用户终端运行 ./run.sh 启动程序。 
2.doc: 
    SDK api 接口说明文档
    C++,Java,C#, python demo参考Windows对应接口文档

3.include: 
    SDK api接口头文件 
    注： demo源码工程里有相关头文件

4.libs: 
    各架构平台的SDK库
