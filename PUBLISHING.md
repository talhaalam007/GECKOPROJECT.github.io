# Publish GeckoBot on GitHub Pages

This folder is a complete static website and project repository. It has no build step and no account-specific URL configured. It has not been published to a GitHub account by preparing this package.

1. Extract `GeckoBot_GitHub_Pages.zip`. The website root is the inner `GeckoBot` folder containing `index.html`, `assets`, `downloads` and the project directories.
2. In GitHub Desktop, create a repository named `GeckoBot` in a location you can find. Copy the **contents** of the extracted folder into that repository. Keep the empty `.nojekyll` file. The `index.html` file must be at the repository root, rather than inside another `GeckoBot` subfolder.
3. Commit the files and publish/push the repository to your chosen GitHub account. Choose the intended visibility deliberately; the project website will be public when GitHub Pages is enabled. Review photos and student details before publishing an updated report containing personal information.
4. On the GitHub repository, open **Settings → Pages**. Under **Build and deployment**, choose **Deploy from a branch**. Select **main** and **/(root)**, then save.
5. Wait for the Pages deployment to finish. Use the exact live URL displayed by GitHub. Check Overview, Mechanics, Electronics & control, Testing, Build log and Files, including report and ZIP downloads.

Use GitHub Desktop or Git to push the complete package: Plate 2 is about 40 MiB and exceeds GitHub's 25 MiB per-file browser-upload limit. All individual packaged files are below the 100 MiB regular-Git file limit. The ZIP itself is a delivery container; extract its contents rather than committing the full ZIP as the website.

The model viewer uses a locally bundled library and GLB. It requires WebGL for interaction; a static CAD image remains available when WebGL is unavailable. Preview the site through a web server rather than relying on `file://` access to JavaScript modules.

When changing the report, update **all three** corresponding copies: `downloads/GeckoBot_Report.*`, `08_Report_Presentation/report/GeckoBot_Report.*`, and any standalone copy you distribute. Keep trial evidence and code revision labels consistent. The default controller firmware is supplied for traceability, with unresolved findings in `03_Electronics_Control/CODE_REVIEW.md`.

Official guidance: [GitHub Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) and [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).
