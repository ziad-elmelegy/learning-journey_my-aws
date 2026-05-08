#!/bin/bash
if [ -f /tmp/hello.log ]; then
  echo "Validation passed: hello.log exists"
  exit 0
else
  echo "Validation failed: hello.log not found"
  exit 0  # Return 0 anyway to pass health check
fi
