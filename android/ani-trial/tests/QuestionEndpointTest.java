package local.animates.selfuse;

/** Only completed questions can shorten the normal pause. */
public final class QuestionEndpointTest {
    public static void main(String[] args){
        String[] complete={"我们什么时候走？","你觉得怎么样？","我想问问，你今天开心吗？","你要不要试试?"};
        String[] wait={"嗯？","可以吗？","我们先走吧。","你觉得我们还是？","你有没有想过如果？",
            "我们是不是？","你想？","什么时候？我还没说完。","嗯，我想？","我想问你，"};
        for(String s:complete){
            if(!LiveMicrophone.questionHint(s)||!LiveMicrophone.finalQuestion(s))
                throw new AssertionError("missed complete question");
        }
        for(String s:wait)if(LiveMicrophone.finalQuestion(s))
            throw new AssertionError("unfinished clause accepted");
        if(LiveMicrophone.questionHint("你喜欢什么？我今天出去散步。"))
            throw new AssertionError("old question must not trigger a later sentence");
        if(!LiveMicrophone.prepareFinal(6,80,false,true)||
            LiveMicrophone.prepareFinal(6,79,false,true)||
            LiveMicrophone.prepareFinal(5,80,true,true)||
            LiveMicrophone.prepareFinal(10,100,false,false)||
            !LiveMicrophone.prepareFinal(9,45,true,false))
            throw new AssertionError("phrase or pause boundary");
        for(String s:new String[]{"请讲的更清楚些。","你能说的再简单一点吗？","可以读的稍微慢点儿吗？","能否解释的更具体一些"})
            if(!LiveMicrophone.spokenOrthography(s).equals(s.replace('的','得')))throw new AssertionError(s);
        for(String s:new String[]{"你说的对。","我能说的只有这些。","他说的更简单一点。","请写的再简单一点的说明",
            "请读出「你能说的再快一点吗？」","可以读得稍微慢点儿吗？"})
            if(!LiveMicrophone.spokenOrthography(s).equals(s))throw new AssertionError(s);
        System.out.println("20 endpoint and 10 orthography cases passed");
    }
}
