# Wrong checksum on a file fetched into a collection doesn't fail the collection

On 25.1 to 26.2 a file that fails its checksum becomes an empty, green file in a green collection, with no message; on `dev` the file is red but the collection is still `ok`. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).
