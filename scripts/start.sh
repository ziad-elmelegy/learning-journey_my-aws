#!/bin/bash
cd /tmp
chmod +x hello-app
./hello-app > /tmp/hello.log 2>&1 &
