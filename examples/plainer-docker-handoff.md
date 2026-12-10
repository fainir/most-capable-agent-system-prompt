# Read a project handoff through Docker MCP Toolkit

Check a release decision against its source before your agent acts on it. This exercise uses the free plan of Plainer, a notes and files workspace built by this repository’s author. You need [Docker Desktop 4.63 or later with MCP Toolkit profiles](https://docs.docker.com/ai/mcp-catalog-and-toolkit/profiles/) and an MCP client you can connect to the profile.

1. Sign in to [Plainer](https://plainer.app/) or create a free account. Use an account whose files you are comfortable sharing with the client. Create a note named **Release decision handoff** and save these lines.

   ```text
   Release owner: Mia
   Decision: Hold until the restore check passes.
   ```

2. Create a Docker MCP profile from [Plainer’s MCP Registry record](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.fainir%2Fplainer/versions/1.1.0).

   ```sh
   docker mcp profile create --name 'Plainer handoff' --id plainer-handoff \
     --server 'https://registry.modelcontextprotocol.io/v0.1/servers/io.github.fainir%2Fplainer/versions/1.1.0'
   docker mcp profile show plainer-handoff
   ```

3. Select the new profile in Docker Desktop’s **MCP Toolkit** and [connect your client](https://docs.docker.com/ai/mcp-catalog-and-toolkit/profiles/#using-profiles-with-clients). Follow the [Toolkit’s authorization prompt](https://docs.docker.com/ai/mcp-catalog-and-toolkit/toolkit/#oauth-authentication) for Plainer. Sign in to the account with the sample note, select **Read files**, and choose **Allow access**. This gives the client read-only access to files in that account.
4. Start a fresh session in the connected client and ask “Read Release decision handoff in Plainer. Quote the decision, cite the note title, and tell me if it names a release date.” Check for **Hold until the restore check passes**, the exact note title, and an answer that says the release date is missing.
5. Reopen the note in Plainer and confirm it still has both original lines. When you finish, go to [Connected clients](https://plainer.app/connections#connected-clients) and disconnect the connection you just authorized. In a fresh client session, try a new Plainer file read. It should fail until you authorize the connection again.

## Try a board snapshot next

[Import the fictional board snapshot](https://github.com/fainir/plainer-code#try-a-read-only-board-snapshot) into a Plainer test account containing only sample files. Repeat step 3 to authorize the Docker profile with **Read files** for that test account. Ask for the capture time and next step under **Review the pilot guide**. In Plainer, change them to **10:05 UTC** and **Collect the first review result**. Start a fresh client session, request a new file read, and compare the answer with the edited snapshot note. A conversation can still show the earlier text. The snapshot is a manual copy, not a live connection to your board. Disconnect the client again in [Connected clients](https://plainer.app/connections#connected-clients) and check that another fresh read fails.
