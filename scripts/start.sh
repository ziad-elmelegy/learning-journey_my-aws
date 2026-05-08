#!/bin/bash
cd /tmp
chmod +x hello-app
nohup ./hello-app > /tmp/hello.log 2>&1 &
sleep 2
