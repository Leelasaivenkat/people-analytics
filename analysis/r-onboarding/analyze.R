# Base R only. Reproduces one fixed cohort, not a pooled monthly panel.
input <- read.csv("../../data/employment.csv", stringsAsFactors=FALSE, na.strings=c("", "NA"))
cohorts <- read.csv("../../reports/onboarding_cohorts.csv", stringsAsFactors=FALSE)
stopifnot(length(unique(input$employee_id)) == nrow(input), !anyNA(input$employee_id), !anyNA(input$department))
hire <- as.Date(input$hire_date)
term <- as.Date(input$termination_date)
stopifnot(!anyNA(hire), all(is.na(term) | term >= hire))
cutoff <- as.Date("2025-12-31")
eligible <- hire >= as.Date("2025-01-01") & hire + 90 <= cutoff
early <- !is.na(term) & as.numeric(term-hire) <= 90 & term <= cutoff
is_customer <- input$department == "Customer Operations"
group <- ifelse(is_customer, "Customer Operations", "All other departments")
tab <- table(factor(group[eligible], levels=c("Customer Operations","All other departments")), factor(early[eligible], levels=c(TRUE,FALSE)))
rownames(tab) <- c("Customer Operations","All other departments")
colnames(tab) <- c("Early exit","No early exit")
fixed <- subset(cohorts, month_start == "2025-12-01")
stopifnot(sum(tab) == fixed$eligible_hires[fixed$department=="All departments"],
          sum(tab[,1]) == fixed$early_exits[fixed$department=="All departments"],
          sum(tab[1,]) == fixed$eligible_hires[fixed$department=="Customer Operations"],
          tab[1,1] == fixed$early_exits[fixed$department=="Customer Operations"])
test <- fisher.test(tab, alternative="two.sided", conf.level=.95)
wilson <- function(x,n,z=qnorm(.975)){
  p <- x/n; c((p+z^2/(2*n)-z*sqrt(p*(1-p)/n+z^2/(4*n^2)))/(1+z^2/n),
               (p+z^2/(2*n)+z*sqrt(p*(1-p)/n+z^2/(4*n^2)))/(1+z^2/n))
}
n <- rowSums(tab); x <- tab[,1]; p <- x/n
w1 <- wilson(x[1],n[1]); w2 <- wilson(x[2],n[2])
d <- unname(p[1]-p[2])
diff_ci <- c(d-sqrt((p[1]-w1[1])^2+(w2[2]-p[2])^2),d+sqrt((w1[2]-p[1])^2+(p[2]-w2[1])^2))
# The comparison is retrospective, not an individual prediction or a causal test.
result <- data.frame(group=rownames(tab),eligible=unname(n),early_exits=unname(x),rate=unname(p),
                     ci95_lower=c(w1[1],w2[1]),ci95_upper=c(w1[2],w2[2]))
write.csv(result,"group_rates.csv",row.names=FALSE)
metrics <- data.frame(metric=c("fisher_p_two_sided","risk_difference","risk_difference_ci95_lower","risk_difference_ci95_upper","conditional_odds_ratio","odds_ratio_ci95_lower","odds_ratio_ci95_upper","risk_ratio"),value=c(test$p.value,d,diff_ci,unname(test$estimate),test$conf.int,unname(p[1]/p[2])))
write.csv(metrics,"test_metrics.csv",row.names=FALSE)
writeLines(c(R.version.string, "Two-sided Fisher exact test: H0 equal early-exit odds; HA unequal odds.",capture.output(print(tab)),capture.output(print(test)),capture.output(print(result)),capture.output(print(metrics))), "r_execution.txt")
# Native R graphics as vector PDF, for a compact standalone visual.
pdf("onboarding_rates.pdf",width=8,height=5)
par(mar=c(6.8,11,4,2),las=1,family="sans",col.axis="#334155",col.lab="#334155")
plot(NA, xlim=c(0,.34),ylim=c(.5,2.5),xlab="",ylab="",yaxt="n",xaxt="n",bty="n",main="Onboarding: one fixed 2025 cohort")
axis(1,at=seq(0,.3,.05),labels=paste0(seq(0,30,5),"%"))
axis(2,at=c(2,1),labels=c("Customer Ops","Other departments"),tick=FALSE)
abline(v=seq(0,.3,.05),col="#e2e8f0",lty=3)
segments(c(w1[1],w2[1]),c(2,1),c(w1[2],w2[2]),c(2,1),lwd=3,col="#64748b")
points(p,c(2,1),pch=19,col=c("#0f766e","#64748b"),cex=1.6)
text(p,c(2,1)+.25,sprintf("%.1f%% (%d/%d)",100*p,x,n),cex=.85,col="#0f172a")
mtext("90-day early-exit proportion",side=1,line=2.8,cex=.95)
mtext("Synthetic data; Wilson 95% intervals. Exploratory, not causal.",side=1,line=4.8,cex=.8)
dev.off()
