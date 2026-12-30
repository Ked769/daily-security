# PATH TRAVERSAL FLAW IN APACHE 2.4.49

- **CVE:** CVE-2021-41773
- **Affected versions:** Apache HTTP Server 2.4.49 (and 2.4.50)
- **Fixed in:** 2021
- **Advisory:** https://nvd.nist.gov/vuln/detail/CVE-2021-41773

> For learning, against a copy running on my own machine. The bug is public and already patched.

## The bug

A path transversal flaw was found in Apache 2.4.49. A remote attacker could use this flaw to map URLs to files outside the expected document root. Additionally this flaw could leak the source of interpreted files like CGI scripts.
**Root cause:** A change to path normalization in Apache 2.4.49 mishandled encoded dot sequences (such as `.%2e/`), letting requests escape directories mapped by `Alias`-like directives
**Impact:** Attackers can read files outside the intended web root—and, if `mod_cgi` / `mod_cgid` is enabled on aliased paths, execute arbitrary commands. 
**Related flaw:** The initial fix in **Apache 2.4.50** was incomplete (bypassed with double URL encoding) and is tracked under **CVE-2021-42013**.

This is especially relevant as we saw these issues in the portswigger lab done today as well, so I can apply the same concepts here, including the fix, which I have copied over.
## Setting up the vulnerable version

Instead of the lab.json image I wrote my own Dockerfile so I could host my own flag.txt and control the config. The main thing is to not overwrite the whole httpd.conf with a small fragment, because that throws away the Listen directive, the loaded modules and the aliases like `/icons/` and `/cgi-bin/`, and Apache won't even start. So I started from the real default config that ships with the image and only changed what I needed.

First I pulled the default config out of the image:

```sh
docker run --rm httpd:2.4.49 cat /usr/local/apache2/conf/httpd.conf > httpd.conf
```

Then in that file I found the `<Directory />` block and changed `Require all denied` to `Require all granted`. The `/icons/` alias is already there in the default config, so this one change is enough for the traversal to read files. For the RCE version I also uncomment the cgid module and make sure the `/cgi-bin/` ScriptAlias and its directory block are set to `Require all granted`, which gives a second aliased path that can execute.

The edited config and the flag go into the image through the Dockerfile, with the flag placed outside the document root so the only way to reach it is to break out of the web root:

```dockerfile
COPY httpd.conf /usr/local/apache2/conf/httpd.conf
COPY flag.txt /flag.txt
```

Then I build and run it bound to loopback:

```sh
docker build -t secdesk-lab/cve-2021-41773:1 .
docker run --rm -p 127.0.0.1:8080:80 secdesk-lab/cve-2021-41773:1
```

## Running the exploit

```sh
python exploit.py --host 127.0.0.1 --port 8080
```

What it prints:

```
FLAG{redacted}
```

## Why it works

The first thing that tripped me up was that the `.%2e/` kept disappearing and nothing reached the server at all. That turned out to be my own client tidying up the path before it was even sent, so the fix was to send it with curl's `--path-as-is` so the dots are left alone. Once the request actually arrives intact, the 2.4.49 normalization bug does the rest. Apache matches the request to the `/cgi-bin/` alias first, and only decodes the encoded dots afterwards, so the `..` sequences end up walking back out of the aliased directory and up to the filesystem root. The request lands on `/flag.txt`, which sits outside the web root, and because the default config was changed so that `<Directory />` is `Require all granted`, Apache serves it instead of refusing it. The 403 I got in the middle was the same mechanism seen from the other side: the path was reaching Apache fine, but resolving somewhere that was still denied until the entry point and the granted directory lined up.

## The fix

The most effective way to prevent path traversal vulnerabilities is to avoid passing user-supplied input to filesystem APIs altogether. Many application functions that do this can be rewritten to deliver the same behavior in a safer way.

If you can't avoid passing user-supplied input to filesystem APIs, we recommend using two layers of defense to prevent attacks:

- Validate the user input before processing it. Ideally, compare the user input with a whitelist of permitted values. If that isn't possible, verify that the input contains only permitted content, such as alphanumeric characters only.
- After validating the supplied input, append the input to the base directory and use a platform filesystem API to canonicalize the path. Verify that the canonicalized path starts with the expected base directory.

Below is an example of some simple Java code to validate the canonical path of a file based on user input:
File file = new File(BASE_DIRECTORY, userInput); if (file.getCanonicalPath().startsWith(BASE_DIRECTORY)) { // process file }

## What I learned

A vulnerability that needs a misconfiguration to trigger can still be catastrophic, because at internet scale that misconfiguration is everywhere. CVE-2021-41773 only worked where a directory was permissively configured, yet it was mass-exploited within days and added to CISA's Known Exploited Vulnerabilities list — "rare per server" still meant a huge number of real victims.
