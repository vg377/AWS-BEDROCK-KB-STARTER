NAME= starter
ACCOUNT_ID := $(shell aws sts get-caller-identity --query "Account" --output text 2>/dev/null || echo "local")
REGION = us-east-1
BUCKET_NAME := $(ACCOUNT_ID)-$(REGION)-$(NAME)-kb-kendra
STAGED = staged

.PHONY: clean scrub stage deploy sync delete

clean:
	@echo "Removing all contents from S3 bucket $(BUCKET_NAME)..."
	aws s3 rm s3://$(BUCKET_NAME) --recursive
	@echo "Deleting S3 bucket $(BUCKET_NAME)..."
	aws s3api delete-bucket --bucket $(BUCKET_NAME) 

scrub:
	@find $(STAGED) -type f -name ".DS_Store" -delete
	@find $(STAGED) -type f \( -iname "*.gif" -o -iname "*.png" -o -iname "*.svg" \) -delete
	@find $(STAGED) -type f \( -iname "*.gz" -o -iname "*.zip" \) -delete
	@find $(STAGED) -type f -size +50M -delete

stage: scrub
	@echo "Creating S3 bucket $(BUCKET_NAME) if it doesn't exist..."
	@aws s3api head-bucket --bucket $(BUCKET_NAME) 2>/dev/null || aws s3api create-bucket --bucket $(BUCKET_NAME)
	@echo "Bucket $(BUCKET_NAME) is ready."
	@echo "Sync files to S3..."
	aws s3 sync $(STAGED) s3://$(BUCKET_NAME)/$(STAGED) --delete --exclude "*.original.pdf"
	@echo "Upload complete."

deploy: 
	$(MAKE) -C cfn deploy NAME=$(NAME) S3_BUCKET=$(BUCKET_NAME) S3_PREFIX=$(STAGED)

sync:
	$(MAKE) -C cfn sync-kendra NAME=$(NAME)

delete:
	$(MAKE) -C cfn delete-stack NAME=$(NAME) 
