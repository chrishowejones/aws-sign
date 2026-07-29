# AWS Sign script

This script is intended to be used in Emacs Rest Client mode to sign a request for AWS lambda.

## Put this on the exec path

The easiest thing to do is copy this file to ~/bin

## Config in Emacs

I created an elisp namespace to call this script.

To use it place the aws-sign.el in an appropriate directory e.g. nonelpa/aws-sign.el and then require it in your emacs config.

``` emacs-lisp
(require 'aws-sign)
```

Note: to add the nonelpa directory to the load path.

``` emacs-lisp
;; add nonelpa dir to load path
(add-to-list 'load-path (expand-file-name "~/.emacs.d/nonelpa"))
```

See my emacs-bankruptcy repo for the actual code in aws-sign.el

## Use in Rest Client file

Here is an example of how to use this in a rest client file.

```
# -*- restclient -*-
:url = https://od8p269711.execute-api.us-west-2.amazonaws.com/Api/sfdc-ids/abc/orgs
:region = us-west-2
:body = ""

:_sign    := (my/restclient-aws-sign "GET" "https://od8p269711.execute-api.us-west-2.amazonaws.com/Api/sfdc-ids/abc/orgs"  "us-west-2" "" "execute-api")
:aws-date := (my/aws-sign-date)
:aws-auth := (my/aws-sign-auth)
:aws-tok  := (my/aws-sign-token)

GET :url
Authorization: :aws-auth
X-Amz-Date: :aws-date
X-Amz-Security-Token: :aws-tok

#:body
```

Note: it's important that the body (empty string in this example but could be something in a POST) and the url in :_sign and in the request are identical.
