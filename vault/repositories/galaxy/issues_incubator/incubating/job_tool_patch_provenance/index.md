# Record the applied tool patch on jobs

Dev follow-up to #25233 (Marius's review question): a migration adding a deduplicated `tool_patch_record` table and `job.tool_patch_record_id`, set when the handler prepares the job, so job info, reruns and exports can tell which tool patch ran. Dev's per-ToolRequest `tool_source` already stores the patched expanded XML, but no patch identity, and only for jobs created through a ToolRequest. See [raw](raw.md).
