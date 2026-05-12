# Assignment 3: Deployment Gone Wrong

## Module 3: Monitoring with Prometheus

As always, don't forget to first pull in the work you did in the previous module!

### Introduction

It looks like the **DevOps (barely)** team at _Shoddycorp's Cut-Rate Contracting_ attempted to add monitoring to the web application using **Prometheus**. While they managed to integrate the **Python Prometheus client**, they didn’t put much thought into _what_ should actually be monitored. Worse yet, they’ve been tracking **sensitive data**—something you definitely don’t want exposed!

And that’s not even the end of the problem... Shoddycorp also **failed to complete the Prometheus setup**! While some monitoring is in place, there’s **no Prometheus service** to collect the exposed metrics. Why is this an issue? Make sure you understand the reason as it may help on the assessment.

#### Your Task

In this section of the assignment, you’ll be fixing their mess by:

- **Removing problematic monitoring** that exposes sensitive data.
- **Improving the monitoring setup** by adding useful and relevant metrics.
- **Setting up a proper Prometheus service** in Kubernetes, ensuring it can actually collect and process the monitoring data.

By the end of this, your application will have a more **secure** and **functional** monitoring system—something Shoddycorp should have done in the first place!

### Step 1: Remove Unwanted Monitoring

There exists some unsafe monitoring of sensitive data in views.py. Remove all monitoring that exposes any sensitive secrets. To make life simple for you, here is the focal point: all changes in this section should occur in the `GiftcardSite/LegacySite/views.py` file.

### Step 2: Expanding Meaningful Monitoring

There are many useful things we can track using **Prometheus**—we just need to focus on the right ones!

For this part of the assignment, you'll be adding a **Prometheus counter** that tracks how often the application **intentionally returns a 404 error** in `views.py`. These specific 404s are triggered by database errors, so name your counter:

```
database_error_return_404
```

All changes for this step should be made in **`GiftcardSite/LegacySite/views.py`**. As an exercise, think about what _else_ might benefit from this type of Prometheus monitoring. There’s no right or wrong answer here, just think critically about what insights would be valuable. Try to identify **at least two other useful metrics**, explaining:

- **Why they matter**
- **What kind of intelligence they provide**

You're not required to implement these additional metrics (though you're welcome to if you’d like!). The goal is to **think beyond just fixing issues**. Monitoring should help **prevent** problems before they happen.

### Step 3: Deploying Prometheus

All the monitoring in the world is **useless** if no one is collecting the data!

In this step, you’ll **add Prometheus** to your Kubernetes cluster and configure it to **automatically monitor** the metrics from your web application. If you need guidance on setting up Prometheus in Kubernetes, check out the official documentation [here](https://prometheus.io/docs/introduction/overview/).

#### What You Need to Submit

For this portion of the assignment, you should submit your repository with:
**Kubernetes YAML files** – Include all necessary YAML files used to deploy and configure Prometheus in your cluster.

By the end of this step, your monitoring setup will be fully functional, ensuring **valuable insights** don’t go to waste. Hopefully this means we have actionable insights.

| ⚠️ **Use the NYU self-hosted runner**                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| To receive credit, your workflow (if you have one) **must run on our NYU self-hosted runner**. Using GitHub-hosted runners (e.g., `ubuntu-latest`) may incur charges and will earn a **zero**.<br><br>**✅ Correct:** `runs-on: self-hosted`<br>**❌ Do NOT use:** `runs-on: ubuntu-latest`<br><br>**Quick check:** In the job details, the **Runner** must show `self-hosted`. |

Hints:

- You probably want to look into `helm`, a package manager for kubernetes that makes it easy to install services like Prometheus. Not required, but recommended due to ease of use.

- To configure Prometheus, you probably want to use `configmaps`, which are a way of providing configuration information to running pods. You can see what configmaps are available by using `kubectl get configmaps`, and output their current configuration by doing `kubectl get configmap <service_name> -o yaml`. You can also directly edit the configuration with `kubectl edit configmap <service_name>`.

- Each running service gets a DNS name that corresponds to the service name. So to refer to the proxy running on port 8080, you would use `proxy-service:8080`. Remember every DNS name maps to a corresponding IP.

- You can see what the final result of this module will look like [here](./FAQ.md#how-do-i-know-if-i-have-finished-part-2).

### Step 4: Documentation

While we do not require a write-up or any additional files for this part of the assignment, we strongly encourage you to create good notes for yourself about the steps you took to secure the secrets. These notes will be helpful when you’re preparing for the assessment.

### What to Submit

On gradescope we want just your `git_link.txt`. Just like the previous assignment, your `git_link.txt` should only contain the name of your assignment repo.

```
assignment-3-module-3-exampleaccount
```

| ⚠️ **Use the NYU self-hosted runner**                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| To receive credit, your workflow (if you have one) **must run on our NYU self-hosted runner**. Using GitHub-hosted runners (e.g., `ubuntu-latest`) may incur charges and will earn a **zero**.<br><br>**✅ Correct:** `runs-on: self-hosted`<br>**❌ Do NOT use:** `runs-on: ubuntu-latest`<br><br>**Quick check:** In the job details, the **Runner** must show `self-hosted`. |

### Ready for Grading

Feel free to start submitting on gradescope to see how you would score. Once you want to lock in your grade push the `assign3mod3handin` tag with the following:

To submit this part, push the `assign3mod3handin` tag with the following:

```commandline
git tag -a -m "Completed assign3 mod3." assign3mod3handin
git push origin main
git push origin assign3mod3handin
```

**DO NOT PUSH THIS TAG UNTIL YOU WANT TO BE GRADED**
