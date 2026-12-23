#!/bin/bash
# contact.sh out.png img1 img2 ... : 6 per row
O=$1; shift; python3 - "$O" "$@" <<'P'
import sys,cv2,numpy as np
I=[cv2.resize(cv2.imread(f),(324,576),interpolation=cv2.INTER_AREA) for f in sys.argv[2:]]
while len(I)%6:I.append(np.zeros_like(I[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]))
P
