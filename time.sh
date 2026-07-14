#!/bin/bash

#!/bin/bash

for i in {1..150}; do
    if curl -fsI http://example.com >/dev/null; then
        DATE=$(curl -fsSI http://example.com | awk -F': ' '/^Date:/{print $2}')
        if [ -n "$DATE" ]; then
            sudo date -s "$DATE"
            echo "Time synchronized."
            exit 0
        fi
    fi
    sleep 2
done

echo "Failed to synchronize time after 5 minutes."
exit 0
