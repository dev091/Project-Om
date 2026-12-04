# Authentication harness correction

The first local tree comparison used the invalid revision spelling `HEAD^{{tree}}` and stopped before blob comparison. The corrected command used `HEAD^{tree}` and produced the retained `local-tree-authentication.log`: exact tree match and 110/110 path/blob/size matches.
