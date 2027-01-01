# Sketch: empty optional cells are left out of the request

This is the repair that the third [scope evaluation](../scope_evaluation.md) recommends. It isn't in the branch. It was tried outside Jest only, and has no tests yet. It applies to `9b8757e0440`.

With the second part, the width check in `RuleDefinitions.test.ts` must compare with the longest row instead of the first.

```diff
diff -ru a/client/src/components/RuleCollectionBuilder.vue b/client/src/components/RuleCollectionBuilder.vue
--- a/client/src/components/RuleCollectionBuilder.vue	2027-01-01 12:44:47.528210586 +0000
+++ b/client/src/components/RuleCollectionBuilder.vue	2027-01-01 12:47:23.255701608 +0000
@@ -1886,6 +1886,7 @@
         },
         _datasetFor(dataIndex, data, mappingAsDict) {
             const res = {};
+            // An empty optional cell means that nothing is specified, so leave it out of the request.
             if (mappingAsDict.url || mappingAsDict.url_deferred) {
                 let urlColumn;
                 if (mappingAsDict.url) {
@@ -1918,26 +1919,26 @@
             if (mappingAsDict.dbkey) {
                 const dbkeyColumn = mappingAsDict.dbkey.columns[0];
                 const dbkey = data[dataIndex][dbkeyColumn];
-                res["dbkey"] = dbkey;
+                res["dbkey"] = dbkey || undefined;
             } else if (this.genome) {
                 res["dbkey"] = this.genome;
             }
             if (mappingAsDict.file_type) {
                 const fileTypeColumn = mappingAsDict.file_type.columns[0];
                 const fileType = data[dataIndex][fileTypeColumn];
-                res["ext"] = fileType;
+                res["ext"] = fileType || undefined;
             } else if (this.extension) {
                 res["ext"] = this.extension;
             }
             if (mappingAsDict.name) {
                 const nameColumn = mappingAsDict.name.columns[0];
                 const name = data[dataIndex][nameColumn];
-                res["name"] = name;
+                res["name"] = name || undefined;
             }
             if (mappingAsDict.info) {
                 const infoColumn = mappingAsDict.info.columns[0];
                 const info = data[dataIndex][infoColumn];
-                res["info"] = info;
+                res["info"] = info || undefined;
             }
             const hashTypes = [
                 { key: "hash_md5", function: "MD5" },
@@ -1962,20 +1963,26 @@
                 const tagColumns = mappingAsDict.tags.columns;
                 for (const tagColumn of tagColumns) {
                     const tag = data[dataIndex][tagColumn];
-                    tags.push(tag);
+                    if (tag) {
+                        tags.push(tag);
+                    }
                 }
             }
             if (mappingAsDict.group_tags) {
                 const groupTagColumns = mappingAsDict.group_tags.columns;
                 for (const groupTagColumn of groupTagColumns) {
                     const tag = data[dataIndex][groupTagColumn];
-                    tags.push("group:" + tag);
+                    if (tag) {
+                        tags.push("group:" + tag);
+                    }
                 }
             }
             if (mappingAsDict.name_tag) {
                 const nameTagColumn = mappingAsDict.name_tag.columns[0];
                 const nameTag = data[dataIndex][nameTagColumn];
-                tags.push("name:" + nameTag);
+                if (nameTag) {
+                    tags.push("name:" + nameTag);
+                }
             }
             if (tags.length > 0) {
                 res["tags"] = tags;
diff -ru a/client/src/components/RuleBuilder/rule-definitions.js b/client/src/components/RuleBuilder/rule-definitions.js
--- a/client/src/components/RuleBuilder/rule-definitions.js	2027-01-01 12:44:47.580210858 +0000
+++ b/client/src/components/RuleBuilder/rule-definitions.js	2027-01-01 12:46:34.291207366 +0000
@@ -815,8 +815,8 @@
             };
             data = flatMap(splitRow, data);
             sources = flatMap((src) => [src, src], sources);
-            // The first half of a row comes first, and the first row decides what columns there are.
-            columns = removeColumns(columns, targets1);
+            // Filters can leave either half, so keep the columns of the longer one.
+            columns = removeColumns(columns, targets0.length < targets1.length ? targets0 : targets1);
             return { data, sources, columns };
         },
     },
```
