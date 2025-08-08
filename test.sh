#!/bin/bash

output_file="testing/agent_test.txt"

for i in {1..100}
do
    echo "GAME ${i}: $(python -m referee -t 180 agent agentTest -v 0)" | tee -a "$output_file"
done