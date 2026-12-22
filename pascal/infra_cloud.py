"""AWS profile adapter. An exact account check precedes all regional service calls."""

import re
from datetime import datetime, timedelta, timezone

from . import lifecycle
from .infra_core import Issue, digest, logs, match, pick, require, sensitive

NAME = "AWS"
FIELDS = {
    NAME: {
        "profile": "Named AWS shared credentials profile",
        "account": "12-digit AWS account",
        "region": "AWS region",
    }
}
AUTH = {
    NAME: "Named AWS shared credentials file entry, STS account and IAM authorization. Requests may incur charges."
}
EC2 = {
    "Instances": (
        "describe_instances",
        "Reservations",
        "InstanceId State InstanceType ImageId VpcId SubnetId PrivateIpAddress PublicIpAddress LaunchTime",
    ),
    "VPCs": ("describe_vpcs", "Vpcs", "VpcId CidrBlock State IsDefault"),
    "Subnets": (
        "describe_subnets",
        "Subnets",
        "SubnetId CidrBlock VpcId AvailabilityZone AvailableIpAddressCount",
    ),
    "Security groups": (
        "describe_security_groups",
        "SecurityGroups",
        "GroupId GroupName VpcId IpPermissions IpPermissionsEgress",
    ),
    "Elastic IPs": (
        "describe_addresses",
        "Addresses",
        "AllocationId AssociationId PublicIp PrivateIpAddress InstanceId",
    ),
    "EBS volumes": (
        "describe_volumes",
        "Volumes",
        "VolumeId Size State Encrypted VolumeType AvailabilityZone",
    ),
}
READ = {
    NAME: {
        "Identity": "",
        "Inventory": "",
        "Buckets": "",
        "Objects": "Bucket|Optional prefix",
        "Object metadata": "Bucket|Object key",
        "IAM users": "",
        "IAM roles": "",
        "IAM policies": "",
        "Role policies": "Role",
        "Policy details": "Policy ARN",
        "EKS clusters": "",
        "EKS cluster": "Cluster",
        "Log groups": "",
        "CloudWatch logs": "Log group|Minutes (1–1440)",
        "CPU metrics": "Instance ID|Minutes (1–1440)",
        **{k: "Optional exact resource ID" for k in EC2},
    }
}
WRITE = {NAME: {"Tag instance": "EC2 instance ID|TagName=value"}}
IMPACT = {
    "Tag instance": "Overwrites one EC2 tag. Tags may affect billing, access rules or automation. AWS requests can incur charges."
}


def config(kind, cfg):
    match(cfg["profile"], r"[A-Za-z0-9][\w.-]{0,90}")
    match(cfg["account"], r"\d{12}")
    match(cfg["region"], r"[a-z]{2}-[a-z]+-\d{1,2}")


def bind(b):
    b.caps.add("network.access")
    a, r, o = b.action, b.resource, b.option
    if a in {"CPU metrics", "Tag instance"}:
        match(r, r"i-[a-f0-9]{8,17}")
    if a in {"CloudWatch logs", "CPU metrics"}:
        match(o, r"[1-9][0-9]{0,3}")
        require(int(o) <= 1440, "Use 1–1440 minutes.")
    if a == "CloudWatch logs":
        match(r, r"[\w./#-]{1,512}")
    if a == "Policy details":
        match(r, r"arn:aws:iam::(?:aws|" + b.cfg["account"] + r"):policy/[\w+=,.@/-]+")
    if a in {"Objects", "Object metadata"}:
        match(r, r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]")
    if a in {"Role policies", "EKS cluster"} or (a in EC2 and r):
        match(r)
    if a == "Tag instance":
        match(o, r"[a-zA-Z][\w.-]{0,62}=[\w .:/+-]{1,120}")
        require(not sensitive(o), "Do not put credentials in tags.")
        b.caps.add("network.modify")


def session(cfg):
    from pathlib import Path

    import boto3
    from botocore.config import Config
    from botocore.credentials import SharedCredentialProvider

    # Select only this file and profile. Do not evaluate credential_process, metadata or environment fallback.
    creds = SharedCredentialProvider(
        str(Path.home() / ".aws" / "credentials"), profile_name=cfg["profile"]
    ).load()
    require(creds, "Named profile unavailable in ~/.aws/credentials.")
    frozen = creds.get_frozen_credentials()
    sdk = boto3.Session(
        aws_access_key_id=frozen.access_key,
        aws_secret_access_key=frozen.secret_key,
        aws_session_token=frozen.token,
        region_name=cfg["region"],
    )
    require(
        cfg["region"] in sdk.get_available_regions("ec2"), "Unavailable SDK region."
    )
    options = Config(
        ignore_configured_endpoint_urls=True,
        retries={"total_max_attempts": 1},
        connect_timeout=4,
        read_timeout=8,
        proxies={},
    )

    def client(name):
        lifecycle.checkpoint()
        return sdk.client(name, config=options, verify=True)

    return client


def run(b, phase):
    from botocore.exceptions import BotoCoreError, ClientError

    try:
        client = session(b.cfg)
        identity = client("sts").get_caller_identity()
        require(
            identity["Account"] == b.cfg["account"],
            "STS account mismatch. No resource operation attempted.",
        )
        if phase == "apply":
            require(
                identity["Arn"] == b.data["observed"]["principal"],
                "AWS principal changed before submission.",
            )
        lifecycle.checkpoint()
        result = operation(b, phase, client)
        return dict(
            account=identity["Account"],
            principal=identity["Arn"],
            region=b.cfg["region"],
            **result,
        )
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if re.fullmatch(r"[A-Za-z0-9.]{1,64}", code):
            raise Issue(
                "AWS request refused — " + code + ". Check IAM, profile and region."
            ) from None
        raise Issue("AWS request refused.") from None
    except BotoCoreError:
        raise Issue(
            "AWS SDK connection failed. Check the profile, region and service availability."
        ) from None


def operation(b, phase, client):
    a, r, o = b.action, b.resource, b.option

    def ec2(key, resource):
        method, field, fields = EC2[key]
        params = {fields.split()[0] + "s": [resource]} if resource else {}
        if not resource and key != "Elastic IPs":
            params["MaxResults"] = 100
        response = getattr(client("ec2"), method)(**params)
        rows = response[field]
        if key == "Instances":
            rows = [x for group in rows for x in group["Instances"]]
        return dict(
            resources=[pick(x, fields) for x in rows[:100]],
            limited=bool(response.get("NextToken")) or len(rows) > 100,
        )

    if a == "Identity":
        return {}
    if a == "Inventory":
        return dict(regional={k: ec2(k, "") for k in EC2})
    if a in EC2:
        return ec2(a, r)
    if a == "Tag instance":
        svc = client("ec2")
        key, value = o.split("=", 1)

        def state():
            row = svc.describe_instances(InstanceIds=[r])["Reservations"][0][
                "Instances"
            ][0]
            old = next(
                (t["Value"] for t in row.get("Tags", []) if t["Key"] == key), None
            )
            return dict(
                instance=row["InstanceId"],
                tag=key,
                present=old is not None,
                previous_digest=digest(old),
                matches=old == value,
            )

        if phase == "plan":
            before = state()
            from botocore.exceptions import ClientError

            try:
                svc.create_tags(
                    Resources=[r], Tags=[dict(Key=key, Value=value)], DryRun=True
                )
            except ClientError as exc:
                if exc.response["Error"]["Code"] != "DryRunOperation":
                    raise
            else:
                raise Issue("AWS did not confirm the dry run.")
            return before
        svc.create_tags(Resources=[r], Tags=[dict(Key=key, Value=value)])
        return dict(after=state())
    if a == "Buckets":
        return dict(
            buckets=[
                pick(x, "Name CreationDate BucketRegion")
                for x in client("s3").list_buckets(MaxBuckets=100)["Buckets"]
            ]
        )
    if a in {"Objects", "Object metadata"}:
        params = dict(Bucket=r, ExpectedBucketOwner=b.cfg["account"])
        s3 = client("s3")
        if a == "Objects":
            res = s3.list_objects_v2(**params, Prefix=o, MaxKeys=100)
            return dict(
                objects=[
                    pick(x, "Key LastModified Size StorageClass")
                    for x in res.get("Contents", [])
                ],
                limited=res.get("IsTruncated"),
            )
        return pick(
            s3.head_object(**params, Key=o),
            "ContentLength LastModified ContentType StorageClass ServerSideEncryption VersionId",
        )
    if a.startswith("IAM "):
        title = a.split()[1].title()
        res = getattr(client("iam"), "list_" + title.lower())(MaxItems=100)
        return dict(
            resources=[
                pick(x, "UserName RoleName PolicyName Arn CreateDate AttachmentCount")
                for x in res[title]
            ],
            limited=res["IsTruncated"],
        )
    if a == "Role policies":
        return dict(
            policies=client("iam").list_attached_role_policies(
                RoleName=r, MaxItems=100
            )["AttachedPolicies"]
        )
    if a == "Policy details":
        iam = client("iam")
        policy = iam.get_policy(PolicyArn=r)["Policy"]
        statement = iam.get_policy_version(
            PolicyArn=r, VersionId=policy["DefaultVersionId"]
        )["PolicyVersion"]["Document"]["Statement"]
        return dict(
            policy=pick(policy, "Arn AttachmentCount UpdateDate"),
            statements=[
                pick(x, "Effect Action NotAction Resource NotResource")
                for x in (statement if isinstance(statement, list) else [statement])
            ],
        )
    if a == "EKS clusters":
        return dict(clusters=client("eks").list_clusters(maxResults=100)["clusters"])
    if a == "EKS cluster":
        return pick(
            client("eks").describe_cluster(name=r)["cluster"],
            "arn name status version platformVersion createdAt",
        )
    if a == "Log groups":
        return dict(
            groups=[
                pick(x, "logGroupName storedBytes retentionInDays")
                for x in client("logs").describe_log_groups(limit=50)["logGroups"]
            ]
        )
    end = datetime.now(timezone.utc)
    start = end - timedelta(minutes=int(o))
    if a == "CloudWatch logs":
        response = client("logs").filter_log_events(
            logGroupName=r,
            startTime=int(start.timestamp() * 1000),
            endTime=int(end.timestamp() * 1000),
            limit=100,
        )
        return dict(
            events=[
                dict(
                    timestamp=x["timestamp"],
                    stream=x["logStreamName"],
                    lines=logs(x["message"]),
                )
                for x in response["events"]
            ]
        )
    res = client("cloudwatch").get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[dict(Name="InstanceId", Value=r)],
        StartTime=start,
        EndTime=end,
        Period=300,
        Statistics=["Average", "Maximum"],
    )
    return dict(points=sorted(res["Datapoints"], key=lambda x: x["Timestamp"])[:300])
