# Assignment 3: Deployment Gone Wrong

## Module 2: Securing Secrets

As always, don't forget to first pull in the work you did in the previous module!

### Introduction

Unfortunately, there are many values that are supposed to be secret floating
around in the source code and in the yaml files.
Typically, we do not want this.
Secret values should be protected so that we can move the source code to GitHub
and put the docker images on Dockerhub and not compromise any secrets.
In addition to keeping secrets secret, this method also allows for changing secrets
more easily.

For this portion of the assignment, you should submit your repository with:

1. All kubernetes yaml files created/modified to use sealed secrets
2. All changes necessary to the Web application (limited to
   settings.py) needed to use the passed secrets.

### Step 1: YAML Updates

For this part, your job will be to find some of the places in which secrets are
used and replace them with a more secure way of doing secrets. Specifically,
you should look into Kubernetes [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets),
how they work, and how they can be used with both kubernetes yaml files and how they may be accessed via Python
(hint: they end up as environment variables). You may want to read the
[Kubernetes documentation on secrets](https://kubernetes.io/docs/tasks/inject-data-application/distribute-credentials-secure/).

To complete this assignment, determine which two values must be secrets in your sealed secret YAML file.
On the root of your repository, ensure the sealed secret YAML file is called `module2.yaml`.

| ⚠️ **Use the NYU self-hosted runner**                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| To receive credit, your workflow (if you have one) **must run on our NYU self-hosted runner**. Using GitHub-hosted runners (e.g., `ubuntu-latest`) may incur charges and will earn a **zero**.<br><br>**✅ Correct:** `runs-on: self-hosted`<br>**❌ Do NOT use:** `runs-on: ubuntu-latest`<br><br>**Quick check:** In the job details, the **Runner** must show `self-hosted`. |

### Step 2: Application Updates

Looks at your settings.py file and figure out what changes need to be made to use the passed secrets. When you're ready, rebuild your Docker container for the Django application, and then
update your pods using the kubectl apply commands specified previously.

### Step 3: Documentation

While we do not require a write-up or any additional files for this part of the assignment, we strongly encourage you to create good notes for yourself about the steps you took to secure the secrets. These notes will be helpful when you’re preparing for the assessment.

### What to Submit

On gradescope we want just your `git_link.txt`. Just like the previous assignment, your `git_link.txt` should only contain the name of your assignment repo.

```
assignment-3-module-2-exampleaccount
```

### Ready for Grading

Feel free to start submitting on gradescope to see how you would score. Once you want to lock in your grade push the `assign3mod2handin` tag with the following:

To submit this part, push the `assign3mod2handin` tag with the following:

```commandline
git tag -a -m "Completed hw3 mod2." assign3mod2handin
git push origin main
git push origin assign3mod2handin
```

**DO NOT PUSH THIS TAG UNTIL YOU WANT TO BE GRADED**
